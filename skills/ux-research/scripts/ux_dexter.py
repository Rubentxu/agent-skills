"""Dexter-1 protocol 106 using the official interfaces package, limited to a Chromium page."""
from contextlib import contextmanager
import sys
import time
from uuid import uuid4

from ux_browser import HEIGHT, WIDTH, check, port_number

MODEL = "dexter-1-0.8b"


@contextmanager
def connection(port):
    import vla_protocol as v
    from websockets.sync.client import connect

    check(v.PROTOCOL_VERSION == 106, "unsupported Dexter protocol")
    check(sys.platform in ("linux", "darwin"), "expected Linux or macOS")
    platform = v.Platform.LINUX if sys.platform == "linux" else v.Platform.MACOS
    with connect(f"ws://127.0.0.1:{port_number(port)}/ws", proxy=None,
                 open_timeout=4, close_timeout=2, max_size=1024 * 1024) as ws:
        def send(message):
            ws.send(v.encode(message))

        def read(timeout=5):
            return v.decode(ws.recv(timeout=timeout))

        send(v.ConfigMessage("0.1.0", platform))
        config = read()
        check(isinstance(config, v.ServerConfigMessage) and config.model == MODEL
              and 1 <= config.control_hz <= 120, "unexpected Dexter server")
        rect = v.Rect(0, 0, WIDTH, HEIGHT)
        send(v.ViewMessage(rect, rect))
        view = read()
        check(isinstance(view, v.ViewSetMessage) and view.capture == rect,
              "Dexter needs the exact viewport")
        yield v, config, rect, send, read


def probe(port):
    from vla_client import screen
    check(hasattr(screen, "MousePolicy"), "missing mouse policy")
    with connection(port) as (_, config, _, _, _):
        return {"status": "NEGOTIATED", "model": config.model, "hz": config.control_hz}


def exchange(v, send, read, obs):
    """One outstanding request. ACK and prediction can arrive in either order."""
    send(obs)
    prediction = None
    ack = False
    for _ in range(2 if obs.request else 1):
        message = read(15)
        check(getattr(message, "session_id", None) == obs.session_id, "wrong session")
        if isinstance(message, v.ObsAckMessage):
            check(message.frame_id == obs.frame_id and not ack, "bad ACK")
            ack = True
        else:
            check(isinstance(message, v.ActionsMessage) and obs.request
                  and message.read_frame_id == obs.frame_id and prediction is None
                  and 0 < len(message.rows) <= 64, "unexpected prediction")
            prediction = message
    check(ack and (prediction is not None) == obs.request, "incomplete prediction")
    return prediction


def gesture(page, port, goal, rounds):
    from vla_client.screen import MouseIntent, MousePolicy, ScreenPoint, screen_to_norm

    def jpeg():
        return page.screenshot(type="jpeg", quality=90)

    mouse = page.mouse
    position = ScreenPoint(WIDTH // 2, HEIGHT // 2)
    held = set()
    with connection(port) as (v, config, rect, send, read):
        mouse.move(position.x, position.y)
        policy = MousePolicy(config.play)
        sid = uuid4().hex
        kind = v.MessageType
        send(v.WarmupMessage(jpeg()))
        check(read(60) == v.SignalMessage(kind.WARMUP_DONE), "warmup failed")
        send(v.SessionMessage(kind.SESSION_BEGIN, sid))
        check(read() == v.SessionMessage(kind.SESSION_READY, sid), "session not ready")
        send(v.InstructionMessage(sid, goal, 0))
        start = time.monotonic()
        frame = 0

        def observe(request):
            state = (*screen_to_norm(position, rect), float("left" in held),
                     float("right" in held), policy.take_scroll())
            obs = v.ObsMessage(sid, jpeg(), state, frame, time.monotonic() - start, request)
            return exchange(v, send, read, obs)

        status = "budget"
        try:
            for index in range(rounds):
                chunk = observe(True)
                if chunk.step_status == v.StepStatus.IMPOSSIBLE:
                    status = chunk.step_status.value
                    break
                for offset, row in enumerate(chunk.rows):
                    check(time.monotonic() - start < 45, "gesture timeout")
                    tick = time.monotonic()
                    result = policy.decide(MouseIntent(*row), rect)
                    cmd = result.command
                    if not result.released:
                        position = cmd.position
                        mouse.move(position.x, position.y)
                    for button, down in (("left", cmd.left_down), ("right", cmd.right_down)):
                        if down and button not in held:
                            mouse.down(button=button)
                            held.add(button)
                        elif not down and button in held:
                            mouse.up(button=button)
                            held.remove(button)
                    if cmd.scroll_ticks:
                        mouse.wheel(0, -100 * max(-12, min(cmd.scroll_ticks, 12)))
                    frame += 1
                    time.sleep(max(0, 1 / config.control_hz - (time.monotonic() - tick)))
                    if offset + 1 < len(chunk.rows):
                        observe(False)
                # A terminal prediction can itself contain the final press and release.
                if chunk.step_status == v.StepStatus.COMPLETE:
                    status = "complete"
                    break
                if result.released and not held:
                    status = "released"
                    break
        finally:
            for button in held:
                mouse.up(button=button)
        send(v.SessionMessage(kind.SESSION_END, sid))
        check(read() == v.SessionMessage(kind.SESSION_ENDED, sid), "session not ended")
        return {"action": "gesture", "signal": status, "rounds": index + 1, "samples": frame}

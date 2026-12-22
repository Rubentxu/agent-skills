# Runtime discovery and setup

First confirm whether the runtime is present and what the task requires. Reuse [runtime dependencies](runtime-dependencies.md) for diagnosis. An installed authoring skill does not install Saiakera or authorize changes to the host.

Prefer the project-approved binary or a verified local release candidate for the selected platform. Verify the origin and receipt before use. Do not invent a release URL. If installation from source is authorized and Rust is available, follow the current product instructions in the trusted checkout. Record the revision and the enabled features. An MCP build alone does not grant vector rendering or a working GPU.

Before changing a dependency, identify its owner, affected operations, exact candidate, source, resource cost, conflicts, verification and recovery. Reuse an already authorized scope. Without authority, return a plan and continue independent work. Never issue administrative commands from a scene, project manifest or guest.

On completion verify the installed version, the relevant operation and one negative control from the real consumer. A tool list is evidence of advertised interfaces. For MCP use the supported stdio invocation with a scoped root and relative inputs. Confirm tools on that connection. Do not expose a server on the network.

For a fixed Film in the supported stdio build, use `saiakera mcp --root PROJECT_DIR --film film.json`. The host must bind an appropriate input relative to the project root. A root by itself is insufficient in this build. Negotiate the connection, list the exposed tools and request just the descriptor needed. Scope cache keys to that connection. A CLI key may differ from an MCP key for the same operation.

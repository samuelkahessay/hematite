// Runs JavaScript in an app that was started with --remote-debugging-port: ask.mjs PORT CODE
const [port, code] = process.argv.slice(2);
const pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const socket = new WebSocket(pages.find((p) => p.type === "page").webSocketDebuggerUrl);
socket.onopen = () => socket.send(JSON.stringify({ id: 1, method: "Runtime.evaluate", params: { expression: `(async () => { ${code} })()`, awaitPromise: true, returnByValue: true } }));
socket.onmessage = (event) => {
  const { result } = JSON.parse(event.data);
  if (result.exceptionDetails) { console.error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text); process.exit(1); }
  console.log(JSON.stringify(result.result.value));
  process.exit(0);
};

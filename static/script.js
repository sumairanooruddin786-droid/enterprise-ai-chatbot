const $ = id => document.getElementById(id);
const KEY = "shopease.chat";
const GREETING = "Hello! I am Ava from ShopEase. How can I help you today?";
let history = [], busy = false;
try { history = JSON.parse(sessionStorage.getItem(KEY)) || []; } catch {}

function bubble(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  $("chat").append(div);
  $("chat").scrollTop = $("chat").scrollHeight;
  return div;
}
function render() {
  $("chat").replaceChildren();
  bubble("assistant", GREETING);
  history.forEach(m => bubble(m.role, m.content));
}
function setBusy(value) {
  busy = value;
  document.querySelectorAll("#send, #clear, #topics button").forEach(b => b.disabled = value);
}

async function send(text) {
  text = text.trim();
  if (busy) return;
  if (!text) { bubble("error", "Please type a message."); return; }
  setBusy(true);
  $("input").value = "";
  bubble("user", text);
  const answer = bubble("assistant typing", "Ava is typing…");
  try {
    const res = await fetch("/api/chat", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message: text, history: history.slice(-12)})});
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || "Something went wrong. Please try again.");
    }
    const reader = res.body.getReader(), decoder = new TextDecoder();
    let reply = "";
    for (;;) {
      const {value, done} = await reader.read();
      if (done) break;
      reply += decoder.decode(value, {stream: true});
      answer.classList.remove("typing");
      answer.textContent = reply;
      $("chat").scrollTop = $("chat").scrollHeight;
    }
    if (!reply) throw new Error("No reply was received. Please try again.");
    history.push({role: "user", content: text}, {role: "assistant", content: reply.slice(0, 4000)});
    try { sessionStorage.setItem(KEY, JSON.stringify(history.slice(-40))); } catch {}
    history = history.slice(-40);
  } catch (error) {
    answer.className = "msg error";
    answer.textContent = error.message;
    $("input").value = text;
  }
  setBusy(false);
  $("input").focus();
}

$("form").onsubmit = e => { e.preventDefault(); send($("input").value); };
$("input").onkeydown = e => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); send($("input").value); }
};
$("topics").onclick = e => { if (e.target.tagName === "BUTTON") send(e.target.textContent); };
$("clear").onclick = () => { history = []; try { sessionStorage.removeItem(KEY); } catch {} render(); };
render();

// app.js - streaming client, multi-agent, localStorage, Prism highlighting
const API_BASE = "http://localhost:8000";
const openChatBtn = document.getElementById('openChatBtn');
const closeChatBtn = document.getElementById('closeChatBtn');
const chatModal = document.getElementById('chatModal');
const chatLog = document.getElementById('chatLog');
const chatInput = document.getElementById('chatInput');
const sendBtn = document.getElementById('sendBtn');
const agentBtns = document.querySelectorAll('.agent-btn');
const themeToggle = document.getElementById('themeToggle');

let currentAgent = 'fixer';
let convo = []; // local messages

// load history
const saved = localStorage.getItem('bb_history_v1');
if (saved) convo = JSON.parse(saved);

// UI wiring
openChatBtn.onclick = () => { chatModal.classList.remove('hidden'); renderAll(); chatInput.focus(); }
closeChatBtn.onclick = () => { chatModal.classList.add('hidden'); }
agentBtns.forEach(b => b.onclick = () => { agentBtns.forEach(x=>x.classList.remove('active')); b.classList.add('active'); currentAgent = b.dataset.agent; });

themeToggle.onclick = () => {
  document.documentElement.classList.toggle('lightmode');
  localStorage.setItem('bb_theme', document.documentElement.classList.contains('lightmode') ? 'light' : 'dark');
}

// load theme
if (localStorage.getItem('bb_theme') === 'light') document.documentElement.classList.add('lightmode');

// render helper
function renderAll(){
  chatLog.innerHTML = '';
  for (const m of convo) renderMessage(m.role, m.text);
  chatLog.scrollTop = chatLog.scrollHeight;
}
function saveHistory(){ localStorage.setItem('bb_history_v1', JSON.stringify(convo)); }

// message rendering with code detection + Prism highlight
function renderMessage(role, text){
  const wrapper = document.createElement('div');
  wrapper.className = 'msg ' + (role==='user' ? 'user' : 'ai');

  // replace triple backtick blocks -> pre.code-block
  const fenceRegex = /```(?:[a-zA-Z0-9_-]+\n)?([\s\S]*?)```/gm;
  let lastIndex = 0;
  let html = '';
  let m;
  while((m = fenceRegex.exec(text)) !== null){
    html += escapeHtml(text.slice(lastIndex, m.index));
    const code = m[1];
    html += `<div class="code-toolbar"><button class="copy-btn" data-code="${escapeHtml(code)}">Copy</button></div>`;
    html += `<pre class="code-block"><code class="language-python">${escapeHtml(code)}</code></pre>`;
    lastIndex = m.index + m[0].length;
  }
  html += escapeHtml(text.slice(lastIndex));
  wrapper.innerHTML = html;
  chatLog.appendChild(wrapper);
  chatLog.scrollTop = chatLog.scrollHeight;

  // highlight newly added code blocks and attach copy handlers
  wrapper.querySelectorAll('pre.code-block code').forEach(el=>{
    if(window.Prism) Prism.highlightElement(el);
  });
  wrapper.querySelectorAll('.copy-btn').forEach(btn=>{
    btn.addEventListener('click', ()=> {
      const code = btn.getAttribute('data-code');
      navigator.clipboard.writeText(code).then(()=> { btn.textContent='Copied'; setTimeout(()=>btn.textContent='Copy',1200); });
    });
  });
}

// small HTML escape
function escapeHtml(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }

// streaming via fetch + ReadableStream (works in modern browsers)
async function streamMessage(userText){
  // push user message immediately
  convo.push({role:'user', text: userText});
  renderMessage('user', userText);
  // create placeholder AI message
  convo.push({role:'ai', text: ''});
  renderMessage('ai', ''); // empty placeholder
  saveHistory();

  const placeholder = chatLog.querySelectorAll('.msg.ai');
  const lastPlaceholder = placeholder[placeholder.length-1];

  // show typing dots in header while streaming
  const typingEl = document.createElement('span');
  typingEl.className = 'typing-dots';
  typingEl.innerHTML = '<span></span><span></span><span></span>';
  document.querySelector('.chat-title').appendChild(typingEl);

  try {
    const res = await fetch(`${API_BASE}/stream`, {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ message: userText, agent: currentAgent, model: 'phi3' })
    });
    if (!res.ok) throw new Error('Server error ' + res.status);

    const reader = res.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';
    let assembled = '';

    while(true){
      const {done, value} = await reader.read();
      if(done) break;
      buffer += decoder.decode(value, {stream:true});
      // parse SSE-like "data: {...}\n\n" blocks (server emits that)
      let idx;
      while((idx = buffer.indexOf('\n\n')) !== -1){
        const block = buffer.slice(0, idx);
        buffer = buffer.slice(idx+2);
        const lines = block.split('\n').filter(Boolean).map(l => l.replace(/^data:\s*/, ''));
        for(const line of lines){
          try {
            const data = JSON.parse(line);
            if(data.delta) {
              assembled += data.delta;
              // update last placeholder DOM element text
              lastPlaceholder.innerHTML = escapeHtml(assembled);
              lastPlaceholder.scrollIntoView({behavior:'smooth', block:'end'});
            } else if(data.done) {
              // final
            }
          } catch(e){
            console.warn('parse', e, line);
          }
        }
      }
    }

    // streaming finished — replace placeholder content in convo
    convo[convo.length-1].text = assembled || '[no response]';
    saveHistory();

    // re-render final block to transform code fences
    lastPlaceholder.remove();
    renderMessage('ai', assembled || '[no response]');
    saveHistory();
  } catch (err) {
    lastPlaceholder.textContent = '[Error contacting server]';
    console.error(err);
  } finally {
    // remove typing dots
    const td = document.querySelector('.typing-dots');
    if(td) td.remove();
  }
}

// send flow
sendBtn.onclick = ()=> {
  const txt = chatInput.value.trim();
  if(!txt) return;
  chatInput.value = '';
  streamMessage(txt);
};
chatInput.addEventListener('keydown', (e)=> { if(e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendBtn.click(); } });

// initial render
renderAll();

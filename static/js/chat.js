// static/js/chat.js

const socket = io(); // connect to server

let activeRoom = null;
let activeOther = null; // other user's email/username we chat with

const messagesDiv = document.getElementById('messages');
const messageInput = document.getElementById('message-input');
const sendBtn = document.getElementById('msbtn');
const chatWith = document.getElementById('contact-name');

// helper: room naming function (deterministic)
function getRoomName(a, b) {
    // use email addresses (or usernames) — ensure same on both sides
    const arr = [a, b].sort();
    return arr.join('||'); // safe delimiter
}

// load history from server
async function loadHistory(other) {
    console.log('Loading history for:', other); // check other
    const res = await fetch(`/messages/${encodeURIComponent(other)}`);
    console.log('Fetch response:', res);
    const msgs = await res.json();
    console.log('Messages received:', msgs);
    
    messagesDiv.innerHTML = '';
    msgs.forEach(addMessageToDOM);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function addMessageToDOM(msg) {
    const me = CURRENT_USER_EMAIL;
    const isMine = msg.sender === me;
    const wrapper = document.createElement('div');
    wrapper.style.margin = '6px 0';
    wrapper.style.textAlign = isMine ? 'right' : 'left';

    const bubble = document.createElement('div');
    bubble.style.display = 'inline-block';
    bubble.style.padding = '8px 12px';
    bubble.style.borderRadius = '12px';
    bubble.style.maxWidth = '70%';
    bubble.style.wordWrap = 'break-word';
    bubble.style.background = isMine ? '#ae00ffff' : '#004cffff';
    bubble.style.boxShadow = '0 1px 2px rgba(0,0,0,0.1)';
    bubble.innerText = msg.content;

    const time = document.createElement('div');
    time.style.fontSize = '11px';
    time.style.opacity = '0.6';
    const t = new Date(msg.timestamp);
    time.innerText = t.toLocaleString();

    wrapper.appendChild(bubble);
    wrapper.appendChild(time);
    messagesDiv.appendChild(wrapper);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// clicking a contact
document.querySelectorAll('.contact-btn').forEach(btn => {
    btn.addEventListener('click', async (e) => {
        const other = btn.getAttribute('data-email'); // yaha correct email aa raha hai ya nahi
        const display = btn.getAttribute('data-display') || other;
        if (!other) return;

        activeOther = other;
        activeRoom = getRoomName(CURRENT_USER_EMAIL, activeOther);

        chatWith.innerText = display;

        socket.emit('join', { room: activeRoom, user: CURRENT_USER_EMAIL });

        await loadHistory(activeOther); // yaha check karo console.log(other)
    });
});


// send message when clicking send
sendBtn.addEventListener('click', () => {
    sendMessage();
});
messageInput.addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        sendMessage();
    }
});

function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || !activeRoom || !activeOther) return;
    const payload = {
        room: activeRoom,
        sender: CURRENT_USER_EMAIL,
        receiver: activeOther,
        content: text
    };
    socket.emit('send_message', payload);
    messageInput.value = '';
}

// receive message event
socket.on('receive_message', (msg) => {
    // If this message belongs to current activeRoom, show it; otherwise (incoming from other chat) you could show notification
    if (!activeRoom) {
        // TODO: show visual cue for new message outside active chat
    }
    // Determine its room:
    const roomOfMsg = getRoomName(msg.sender, msg.receiver);
    if (roomOfMsg === activeRoom) {
        addMessageToDOM(msg);
    } else {
        // you can highlight the contact button for incoming message
        const buttons = document.querySelectorAll('.contact-btn');
        buttons.forEach(b => {
            if (b.getAttribute('data-email') === msg.sender) {
                b.style.border = '2px solid #4CAF50';
            }
        });
    }
});

// optional status events
socket.on('status', (data) => {
    console.log('status:', data);
});


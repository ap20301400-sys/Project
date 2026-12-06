(function () {
    const box = document.getElementById('messages');
    const form = document.getElementById('chat-form');
    const input = document.getElementById('chat-input');
    const errorBox = document.getElementById('chat-error');
    const messagesUrl = box.dataset.messagesUrl;
    const sendUrl = box.dataset.sendUrl;

    const seen = new Set();    
    const mineTicks = {};      
    let lastId = 0;
    let deliveredUpTo = 0;     
    let readUpTo = 0;           
    let sending = false;
    let clearedAt = null;      

    function nearBottom() {
        return box.scrollHeight - box.scrollTop - box.clientHeight < 80;
    }

    function scrollDown() {
        box.scrollTop = box.scrollHeight;
    }

    function resize() {
        input.style.height = 'auto';
        const border = input.offsetHeight - input.clientHeight;
        const full = input.scrollHeight + border;
        input.style.height = Math.min(full, 150) + 'px';
        input.style.overflowY = full > 150 ? 'auto' : 'hidden';
    }

    function setTick(tick, id) {
        if (id <= readUpTo) {
            tick.textContent = '✓✓';
            tick.style.color = '#86efac';
            tick.title = 'Прочитано';
        } else if (id <= deliveredUpTo) {
            tick.textContent = '✓✓';
            tick.style.color = 'rgba(255, 255, 255, 0.6)';
            tick.title = 'Доставлено';
        } else {
            tick.textContent = '✓';
            tick.style.color = 'rgba(255, 255, 255, 0.6)';
            tick.title = 'Отправлено';
        }
    }

    function applyStatuses(delivered, read) {
        deliveredUpTo = Math.max(deliveredUpTo, delivered || 0);
        readUpTo = Math.max(readUpTo, read || 0);
        Object.keys(mineTicks).forEach(function (id) {
            setTick(mineTicks[id], Number(id));
        });
    }

    function resetChat() {
        box.replaceChildren();
        seen.clear();
        Object.keys(mineTicks).forEach(function (id) { delete mineTicks[id]; });
        lastId = 0;
        deliveredUpTo = 0;
        readUpTo = 0;

        const note = document.createElement('div');
        note.id = 'empty-note';
        note.className = 'text-muted text-center small mt-3';
        note.textContent = 'Сообщений пока нет. Напишите первым!';
        box.appendChild(note);
    }

    function addMessage(m) {
        if (seen.has(m.id)) return;
        seen.add(m.id);
        if (m.id > lastId) lastId = m.id;

        const note = document.getElementById('empty-note');
        if (note) note.remove();

        const row = document.createElement('div');
        row.className = 'd-flex mb-2 ' + (m.mine ? 'justify-content-end' : 'justify-content-start');

        const bubble = document.createElement('div');
        bubble.className = 'px-3 py-2 rounded-3 ' + (m.mine ? 'bg-primary text-white' : 'bg-white border');
        bubble.style.maxWidth = '75%';

        const text = document.createElement('div');
        text.style.whiteSpace = 'pre-wrap';
        text.style.wordBreak = 'break-word';
        text.textContent = m.text;

        const time = document.createElement('div');
        time.className = 'small text-end ' + (m.mine ? 'text-white-50' : 'text-muted');
        time.textContent = m.time;

        if (m.mine) {
            const tick = document.createElement('span');
            tick.className = 'ms-1';
            time.append(' ', tick);
            mineTicks[m.id] = tick;
            setTick(tick, m.id);
        }

        bubble.append(text, time);
        row.appendChild(bubble);
        box.appendChild(row);
    }

    async function poll(force) {
        if (document.hidden && !force) return;
        const read = document.visibilityState === 'visible' ? '&read=1' : '';
        try {
            const response = await fetch(messagesUrl + '?after=' + lastId + read);
            if (!response.ok) return;
            const data = await response.json();

            if (clearedAt === null) {
                clearedAt = data.cleared_at;
            } else if (data.cleared_at !== clearedAt) {
                clearedAt = data.cleared_at;
                resetChat();
                return poll(true);
            }

            if (data.messages.length) {
                const stick = nearBottom();
                data.messages.forEach(addMessage);
                if (stick) scrollDown();
            }
            applyStatuses(data.delivered_up_to, data.read_up_to);
            if (window.updateChatBadge) window.updateChatBadge(data.unread_total);
        } catch (e) { }
    }

    async function send() {
        const text = input.value.trim();
        if (!text || sending) return;
        sending = true;
        errorBox.textContent = '';
        try {
            const response = await fetch(sendUrl, { method: 'POST', body: new FormData(form) });
            if (response.ok) {
                addMessage(await response.json());
                input.value = '';
                resize();
                scrollDown();
            } else {
                const data = await response.json().catch(() => ({}));
                errorBox.textContent = data.error || 'Не удалось отправить сообщение.';
            }
        } catch (e) {
            errorBox.textContent = 'Нет связи с сервером. Попробуйте ещё раз.';
        }
        sending = false;
        input.focus();
    }

    input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
            e.preventDefault();
            send();
        }
    });
    input.addEventListener('input', resize);
    form.addEventListener('submit', function (e) {
        e.preventDefault();
        send();
    });

    poll(true).then(scrollDown);
    setInterval(poll, 3000);
    input.focus();
})();
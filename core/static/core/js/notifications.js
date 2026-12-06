(function () {
    const url = document.body.dataset.notificationsUrl;
    if (!url) return;                      

    function setBadge(id, n) {
        const el = document.getElementById(id);
        if (!el) return;
        el.textContent = n > 99 ? '99+' : n;
        el.classList.toggle('d-none', !n);
    }

    window.updateChatBadge = function (n) { setBadge('chat-badge', n); };

    async function pollBadges() {
        if (document.hidden) return;      
        try {
            const response = await fetch(url);
            if (!response.ok) return;
            const data = await response.json();
            setBadge('partner-badge', data.partners);
            setBadge('friend-badge', data.friends);
            setBadge('chat-badge', data.unread);
        } catch (e) {}
    }

    setInterval(pollBadges, 4000);
})();
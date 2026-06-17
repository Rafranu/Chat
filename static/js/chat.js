(function () {
    'use strict';

    function scrollToBottom(container) {
        if (!container) return;
        requestAnimationFrame(function () {
            container.scrollTop = container.scrollHeight;
        });
    }

    function formatDate(dateStr) {
        if (!dateStr) return '';
        try {
            return new Date(dateStr).toLocaleString('es-ES', {
                day: '2-digit', month: '2-digit', year: '2-digit',
                hour: '2-digit', minute: '2-digit'
            });
        } catch (e) {
            return dateStr;
        }
    }

    function buildAttachmentHtml(attachment) {
        if (!attachment) return '';
        const ext = attachment.split('.').pop().toLowerCase();
        const url = '/static/uploads/' + attachment;
        if (['png', 'jpg', 'jpeg', 'gif'].includes(ext)) {
            return '<img src="' + url + '" alt="adjunto" class="mt-2 max-h-48 max-w-xs rounded-lg border border-slate-700">';
        }
        return '<a href="' + url + '" download class="mt-2 inline-flex items-center gap-1 text-sm text-indigo-400 hover:text-indigo-300 transition-colors duration-200">Descargar adjunto</a>';
    }

    function createMessageElement(m, options) {
        options = options || {};
        const canDelete = options.canDelete || false;
        const csrfToken = options.csrfToken || '';
        const currentUser = options.currentUser || '';
        const roomOwner = options.roomOwner || '';
        const isAdmin = options.isAdmin || false;

        const isOwn = m.username === currentUser;
        const showDelete = canDelete && (isOwn || currentUser === roomOwner || isAdmin);

        const el = document.createElement('div');
        el.className = 'message-item group flex gap-3 rounded-xl px-3 py-2 transition-all duration-200 hover:bg-slate-800/50';
        el.dataset.messageId = m.id;

        const avatarColor = 'hsl(' + ((m.username || '').charCodeAt(0) * 7 % 360) + ', 60%, 45%)';
        el.innerHTML =
            '<div class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-xs font-semibold text-white" style="background:' + avatarColor + '">' +
                (m.username ? m.username.charAt(0).toUpperCase() : '?') +
            '</div>' +
            '<div class="min-w-0 flex-1">' +
                '<div class="flex items-baseline gap-2">' +
                    '<span class="text-sm font-semibold text-slate-200">' + escapeHtml(m.username || '') + '</span>' +
                    '<span class="text-xs text-slate-500">' + formatDate(m.created_at) + '</span>' +
                '</div>' +
                '<p class="mt-0.5 break-words text-sm text-slate-300">' + escapeHtml(m.content || '') + '</p>' +
                buildAttachmentHtml(m.attachment) +
            '</div>' +
            (showDelete
                ? '<button type="button" class="delete-message-btn shrink-0 self-start rounded-lg p-1.5 text-slate-500 opacity-0 transition-all duration-200 hover:bg-red-500/20 hover:text-red-400 group-hover:opacity-100" data-message-id="' + m.id + '" title="Eliminar">' +
                    '<svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>' +
                  '</button>'
                : '');

        if (showDelete) {
            el.querySelector('.delete-message-btn').addEventListener('click', function () {
                deleteMessage(m.id, el, csrfToken);
            });
        }

        return el;
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    async function deleteMessage(messageId, element, csrfToken) {
        const formData = new FormData();
        formData.append('message_id', messageId);
        formData.append('csrf_token', csrfToken);

        try {
            const res = await fetch('/delete_message', {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });

            if (!res.ok) throw new Error('Error al eliminar');

            element.classList.add('animate-fade-out');
            setTimeout(function () { element.remove(); }, 300);

            if (window.ChatApp && window.ChatApp.showToast) {
                window.ChatApp.showToast('Mensaje eliminado', 'message');
            }
        } catch (err) {
            if (window.ChatApp && window.ChatApp.showToast) {
                window.ChatApp.showToast('No se pudo eliminar el mensaje', 'error');
            }
        }
    }

    async function sendMessage(form, container, options) {
        const input = form.querySelector('[name="content"]');
        const fileInput = form.querySelector('[name="file"]');
        const submitBtn = form.querySelector('[type="submit"]');
        const content = input.value.trim();

        if (!content) return;

        const formData = new FormData(form);
        submitBtn.disabled = true;

        try {
            const res = await fetch('/send', {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.error || 'Error al enviar');
            }

            input.value = '';
            if (fileInput) fileInput.value = '';

            const existing = container.querySelector('[data-message-id="' + data.id + '"]');
            if (!existing) {
                const empty = container.querySelector('#empty-state');
                if (empty) empty.remove();
                container.appendChild(createMessageElement(data, options));
                scrollToBottom(container);
            }
        } catch (err) {
            if (window.ChatApp && window.ChatApp.showToast) {
                window.ChatApp.showToast(err.message || 'Error al enviar el mensaje', 'error');
            }
        } finally {
            submitBtn.disabled = false;
            input.focus();
        }
    }

    function initMobileSidebars() {
        const toggleSubjects = document.getElementById('toggle-subjects');
        const toggleRooms = document.getElementById('toggle-rooms');
        const subjectsSidebar = document.getElementById('subjects-sidebar');
        const roomsSidebar = document.getElementById('rooms-sidebar');
        const overlay = document.getElementById('sidebar-overlay');

        function closeAll() {
            subjectsSidebar?.classList.add('-translate-x-full');
            roomsSidebar?.classList.add('-translate-x-full');
            roomsSidebar?.classList.remove('translate-x-0');
            overlay?.classList.add('hidden');
        }

        toggleSubjects?.addEventListener('click', function () {
            subjectsSidebar?.classList.toggle('-translate-x-full');
            overlay?.classList.remove('hidden');
        });

        toggleRooms?.addEventListener('click', function () {
            roomsSidebar?.classList.toggle('-translate-x-full');
            roomsSidebar?.classList.toggle('translate-x-0');
            overlay?.classList.remove('hidden');
        });

        overlay?.addEventListener('click', closeAll);
    }

    function initChatRoom(config) {
        const form = document.getElementById('message-form');
        const container = document.getElementById('messages-container');
        if (!form || !container) return;

        scrollToBottom(container);

        form.addEventListener('submit', function (e) {
            e.preventDefault();
            sendMessage(form, container, config);
        });

        let lastId = 0;
        container.querySelectorAll('.message-item').forEach(function (el) {
            const id = parseInt(el.dataset.messageId, 10);
            if (id > lastId) lastId = id;
        });

        function appendIfNew(m) {
            if (!m.id || m.id <= lastId) return;
            const existing = container.querySelector('[data-message-id="' + m.id + '"]');
            if (existing) return;
            const empty = container.querySelector('#empty-state');
            if (empty) empty.remove();
            container.appendChild(createMessageElement(m, config));
            lastId = m.id;
            scrollToBottom(container);
        }

        if (window.EventSource) {
            try {
                const es = new EventSource('/stream/' + config.roomId);
                es.onmessage = function (e) {
                    try {
                        const m = JSON.parse(e.data);
                        if (m.username && m.content !== undefined) {
                            appendIfNew(m);
                        }
                    } catch (err) { /* ignore parse errors */ }
                };
                es.onerror = function () { /* SSE may reconnect */ };
            } catch (e) {
                startPolling(config.roomId, appendIfNew);
            }
        } else {
            startPolling(config.roomId, appendIfNew);
        }

        initMobileSidebars();
    }

    function startPolling(roomId, appendIfNew) {
        setInterval(async function () {
            try {
                const res = await fetch('/messages/' + roomId + '.json');
                if (!res.ok) return;
                const data = await res.json();
                if (!Array.isArray(data)) return;
                data.filter(function (m) { return m.id; })
                    .sort(function (a, b) { return a.id - b.id; })
                    .forEach(appendIfNew);
            } catch (e) { /* ignore */ }
        }, 3000);
    }

    window.ChatRoom = { init: initChatRoom, scrollToBottom: scrollToBottom };
})();

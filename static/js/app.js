(function () {
    'use strict';

    const TOAST_DURATION = 4000;

    function initToasts() {
        document.querySelectorAll('.toast').forEach(function (toast) {
            const dismiss = function () {
                toast.style.opacity = '0';
                toast.style.transform = 'translateX(100%)';
                setTimeout(function () { toast.remove(); }, 200);
            };

            const btn = toast.querySelector('.toast-dismiss');
            if (btn) btn.addEventListener('click', dismiss);

            setTimeout(dismiss, TOAST_DURATION);
        });
    }

    function showToast(message, category) {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        const isError = category === 'error';
        toast.className = 'toast pointer-events-auto animate-slide-in flex items-start gap-3 rounded-xl border px-4 py-3 shadow-xl backdrop-blur-sm transition-all duration-200 ' +
            (isError
                ? 'border-red-500/30 bg-red-950/90 text-red-100'
                : 'border-indigo-500/30 bg-slate-800/95 text-slate-100');

        toast.innerHTML = '<p class="text-sm"></p><button type="button" class="toast-dismiss ml-2 shrink-0 text-slate-400 hover:text-white transition-colors duration-200" aria-label="Cerrar">&times;</button>';
        toast.querySelector('p').textContent = message;
        container.appendChild(toast);

        const dismiss = function () {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(function () { toast.remove(); }, 200);
        };

        toast.querySelector('.toast-dismiss').addEventListener('click', dismiss);
        setTimeout(dismiss, TOAST_DURATION);
    }

    window.ChatApp = window.ChatApp || {};
    window.ChatApp.showToast = showToast;

    document.addEventListener('DOMContentLoaded', initToasts);
})();

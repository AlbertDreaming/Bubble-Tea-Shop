document.addEventListener('DOMContentLoaded', function () {
    const toggle = document.getElementById('theme-toggle');
    const icon = document.getElementById('theme-icon');

    function updateIcon(dark) {
        if (!icon) return;
        icon.className = dark ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
    }

    // Initialize icon based on saved preference or current class
    const saved = (function () {
        try { return localStorage.getItem('theme'); } catch (e) { return null; }
    })();
    const initialDark = document.documentElement.classList.contains('dark-theme') || saved === 'dark';
    updateIcon(initialDark);

    if (!toggle) return;

    toggle.addEventListener('click', function () {
        try {
            const nowDark = document.documentElement.classList.toggle('dark-theme');
            localStorage.setItem('theme', nowDark ? 'dark' : 'light');
            updateIcon(nowDark);
        } catch (e) { console.error(e); }
    });
});

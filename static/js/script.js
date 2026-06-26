// Global scripts for theme toggles and dismissible notices

document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme toggle functionality
    const themeToggleBtn = document.getElementById('theme-toggle');
    const rootHtml = document.documentElement;
    
    // Check local storage for preference
    const savedTheme = localStorage.getItem('theme') || 'dark';
    rootHtml.setAttribute('data-theme', savedTheme);
    updateThemeIcon(themeToggleBtn, savedTheme);
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = rootHtml.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            rootHtml.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(themeToggleBtn, newTheme);
        });
    }

    // 2. Autohide flash alerts after 5 seconds
    const alerts = document.querySelectorAll('.flash-message');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            alert.style.transition = 'all 0.5s ease';
            setTimeout(() => {
                alert.remove();
            }, 500);
        }, 5000);
    });
});

function updateThemeIcon(btn, theme) {
    if (!btn) return;
    if (theme === 'light') {
        btn.innerHTML = '🌙'; // moon icon for switching to dark
        btn.title = "Switch to Dark Mode";
    } else {
        btn.innerHTML = '☀️'; // sun icon for switching to light
        btn.title = "Switch to Light Mode";
    }
}

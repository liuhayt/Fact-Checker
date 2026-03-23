// Счётчик символов в textarea
const textarea  = document.getElementById('text');
const charCount = document.getElementById('charCount');

if (textarea && charCount) {
    textarea.addEventListener('input', () => {
        charCount.textContent = textarea.value.length;
    });
}

// Показ индикатора загрузки при отправке формы
const form      = document.getElementById('checkForm');
const btnText   = document.querySelector('.btn-text');
const btnLoader = document.querySelector('.btn-loader');
const submitBtn = document.getElementById('submitBtn');

if (form) {
    form.addEventListener('submit', (e) => {
        const text = textarea ? textarea.value.trim() : '';
        if (!text) {
            e.preventDefault();
            textarea.focus();
            return;
        }
        // Показываем состояние загрузки
        if (btnText)   btnText.style.display   = 'none';
        if (btnLoader) btnLoader.style.display  = 'inline';
        if (submitBtn) submitBtn.disabled       = true;
    });
}

// Анимация прогресс-бара на странице результата
document.addEventListener('DOMContentLoaded', () => {
    const bar = document.querySelector('.progress-bar');
    if (bar) {
        const targetWidth = bar.style.width;
        bar.style.width   = '0%';
        // Небольшая задержка для плавной анимации
        setTimeout(() => { bar.style.width = targetWidth; }, 100);
    }
});

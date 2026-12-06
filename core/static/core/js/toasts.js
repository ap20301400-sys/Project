/* Всплывающие уведомления (Bootstrap toast).
 * Сервер кладёт сообщения в разметку страницы, а здесь мы их показываем.
 * Исчезают сами через 4 секунды (data-bs-delay в шаблоне).
 */
document.querySelectorAll('.toast').forEach(function (el) {
    new bootstrap.Toast(el).show();
});
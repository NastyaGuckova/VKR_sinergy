<?php
/**
 * Функции темы Extreme Tourism
 */

// Инициализация сессии для капчи
if (!session_id()) {
    add_action('init', 'start_session', 1);
}
function start_session() {
    if (!session_id()) {
        session_start();
    }
}

// Генерация случайного вопроса для капчи
function generate_captcha_question() {
    // Массив с вопросами и ответами
    $questions = array(
        array('question' => 'Сколько будет 2 + 3?', 'answer' => 5),
        array('question' => 'Сколько будет 5 + 4?', 'answer' => 9),
        array('question' => 'Сколько будет 7 + 2?', 'answer' => 9),
        array('question' => 'Сколько будет 3 + 6?', 'answer' => 9),
        array('question' => 'Сколько будет 4 + 5?', 'answer' => 9),
        array('question' => 'Сколько будет 1 + 8?', 'answer' => 9),
        array('question' => 'Сколько будет 10 - 3?', 'answer' => 7),
        array('question' => 'Сколько будет 9 - 2?', 'answer' => 7),
        array('question' => 'Сколько будет 8 - 1?', 'answer' => 7),
        array('question' => 'Сколько будет 6 - 4?', 'answer' => 2),
        array('question' => 'Сколько будет 5 - 3?', 'answer' => 2),
        array('question' => 'Сколько будет 4 × 2?', 'answer' => 8),
        array('question' => 'Сколько будет 2 × 4?', 'answer' => 8),
        array('question' => 'Сколько будет 15 ÷ 3?', 'answer' => 5),
        array('question' => 'Сколько будет 10 ÷ 2?', 'answer' => 5),
        array('question' => 'Сколько будет 3 + 4?', 'answer' => 7),
        array('question' => 'Сколько будет 8 + 1?', 'answer' => 9),
        array('question' => 'Сколько будет 6 + 3?', 'answer' => 9),
        array('question' => 'Сколько будет 7 - 5?', 'answer' => 2),
        array('question' => 'Сколько будет 9 - 4?', 'answer' => 5),
    );
    
    // Выбираем случайный вопрос
    $random_key = array_rand($questions);
    $question = $questions[$random_key];
    
    // Сохраняем правильный ответ в сессии
    $_SESSION['captcha_answer'] = $question['answer'];
    $_SESSION['captcha_question'] = $question['question'];
    
    return $question;
}

// Шорткод для вывода поля капчи (БЕЗ квадратных скобок в регистрации!)
function captcha_field_shortcode() {
    $captcha = generate_captcha_question();
    
    ob_start();
    ?>
    <div class="form-group captcha-field">
        <label style="color:#333" for="captcha"><?php echo esc_html($captcha['question']); ?></label>
        <input type="number" id="captcha" name="captcha" placeholder="Введите ответ" required>
        <small style="color: #666; font-size: 12px;">Защита от спама. Просто введите правильный ответ.</small>
    </div>
    <?php
    return ob_get_clean();
}
add_shortcode('captcha_field', 'captcha_field_shortcode'); // ← ИСПРАВЛЕНО: без квадратных скобок!

// Обработчик формы бронирования туров с динамической капчей
function handle_booking_form() {
    // Получаем данные из формы
    $name = sanitize_text_field($_POST['name']);
    $email = sanitize_email($_POST['email']);
    $phone = sanitize_text_field($_POST['phone']);
    $tour = sanitize_text_field($_POST['tour']);
    $captcha = isset($_POST['captcha']) ? intval($_POST['captcha']) : 0;
    
    // ========== ПРОВЕРКА КАПЧИ ==========
    if (!isset($_SESSION['captcha_answer'])) {
        wp_send_json_error('Ошибка сессии. Пожалуйста, обновите страницу и попробуйте снова.');
    }
    
    $correct_answer = intval($_SESSION['captcha_answer']);
    
    if ($captcha !== $correct_answer) {
        // Генерируем новый вопрос после неудачной попытки
        generate_captcha_question();
        wp_send_json_error('Неправильный ответ на вопрос. Пожалуйста, попробуйте снова.');
    }
    
    // Очищаем сессию после успешной отправки
    unset($_SESSION['captcha_answer']);
    unset($_SESSION['captcha_question']);
    // ========== КОНЕЦ ПРОВЕРКИ КАПЧИ ==========
    
    // Валидация полей
    if (empty($name) || empty($email) || empty($phone) || empty($tour)) {
        wp_send_json_error('Все поля обязательны для заполнения');
    }
    
    // Названия туров для красивого отображения
    $tours = array(
        'elbrus' => 'Горы Кавказа',
        'baikal' => 'Ледяной Байкал',
        'kamchatka' => 'Вулканы Камчатки'
    );
    
    $tour_name = isset($tours[$tour]) ? $tours[$tour] : $tour;
    
    // Данные письма
    $to = 'extremetourism@mail.ru'; // ← ЗАМЕНИТЕ НА ВАШУ ПОЧТУ!
    $subject = 'Новая заявка на тур: ' . $tour_name;
    
    $body = "Новая заявка на бронирование тура:\n";
    $body .= "================================\n\n";
    $body .= "Имя: $name\n";
    $body .= "Email: $email\n";
    $body .= "Телефон: $phone\n";
    $body .= "Выбранный тур: $tour_name\n\n";
    $body .= "================================\n";
    $body .= "Дата заявки: " . date('d.m.Y H:i') . "\n";
    
    $headers = array(
        'Content-Type: text/plain; charset=UTF-8',
        'From: Сайт <extremetourism@mail.ru>',
        'Reply-To: ' . $email
    );
    
    // Отправка письма
    $sent = wp_mail($to, $subject, $body, $headers);
    
    if ($sent) {
        wp_send_json_success('Спасибо! Ваша заявка на тур "' . $tour_name . '" отправлена. Мы свяжемся с вами в ближайшее время.');
    } else {
        wp_send_json_error('Ошибка отправки. Пожалуйста, попробуйте позже.');
    }
    
    wp_die();
}
add_action('wp_ajax_booking_form', 'handle_booking_form');
add_action('wp_ajax_nopriv_booking_form', 'handle_booking_form');

// Скрыть иконку reCAPTCHA (если осталась)
function hide_recaptcha_badge() {
    echo '<style>.grecaptcha-badge { display: none !important; }</style>';
}
add_action('wp_footer', 'hide_recaptcha_badge');

?>
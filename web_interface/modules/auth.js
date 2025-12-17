// Модуль авторизации (упрощенный - без OAuth)
class AuthManager {
    constructor() {
        this.apiBaseUrl = 'http://localhost:8880/api';
        this.user = null;
        this.isAuthenticated = true; // Всегда авторизованы
    }

    // Проверка авторизации (всегда возвращает true)
    async checkAuthentication() {
        this.isAuthenticated = true;
        this.user = { id: 'anonymous', email: 'anonymous@securetranscribe.local', name: 'Anonymous' };
        return true;
    }

    // Получение информации о текущем пользователе (упрощенное)
    async getCurrentUser() {
        // Авторизация отключена, возвращаем анонимного пользователя
        if (!this.user) {
            this.user = { id: 'anonymous', email: 'anonymous@securetranscribe.local', name: 'Anonymous' };
        }
        return this.user;
    }

    // Функция выхода
    async logout() {
        // Выход не требуется, так как авторизация отключена
        console.log('Авторизация отключена, выход не требуется');
    }

    // Проверка валидности сессии
    isSessionValid() {
        return this.isAuthenticated && this.user !== null;
    }

    // Получение токена из cookies (если нужно)
    getAuthToken() {
        return null; // Токены не используются
    }

    // Инициализация Google OAuth входа (отключено)
    initiateGoogleLogin() {
        console.log('Авторизация отключена');
    }

    // Получение имени пользователя для отображения
    getUserDisplayName() {
        if (this.user) {
            return this.user.name || this.user.email || 'Пользователь';
        }
        return 'Пользователь';
    }

    // Получение email пользователя
    getUserEmail() {
        if (this.user) {
            return this.user.email || '';
        }
        return '';
    }

    // Получение аватара пользователя
    getUserPicture() {
        if (this.user && this.user.picture) {
            return this.user.picture;
        }
        return null;
    }

    // Инициализация (без проверки авторизации)
    async init() {
        // Авторизация отключена, всегда возвращаем true
        await this.checkAuthentication();
        return true;
    }
}

// Экспорт для использования в других модулях
window.AuthManager = AuthManager;

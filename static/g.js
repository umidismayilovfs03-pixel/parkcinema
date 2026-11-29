
document.addEventListener("DOMContentLoaded", () => {
    // MOBİL MENYU
    const menuButton = document.querySelector(
        ".menu-toggle, #menu-toggle, [data-menu-toggle]"
    );

    const navigation = document.querySelector(
        ".nav-links, header nav ul, .navbar nav ul"
    );

    if (menuButton && navigation) {
        menuButton.setAttribute("aria-expanded", "false");

        menuButton.addEventListener("click", () => {
            const isOpen = navigation.classList.toggle("show");

            menuButton.setAttribute("aria-expanded", String(isOpen));
            menuButton.setAttribute(
                "aria-label",
                isOpen ? "Menyunu bağla" : "Menyunu aç"
            );
        });

        navigation.querySelectorAll("a").forEach(link => {
            link.addEventListener("click", () => {
                navigation.classList.remove("show");
                menuButton.setAttribute("aria-expanded", "false");
            });
        });
    }

    // AKTİV MENYU LİNKİ
    const currentPage = window.location.pathname.toLowerCase();

    document.querySelectorAll("nav a").forEach(link => {
        const href = link.getAttribute("href");

        if (!href) return;

        const normalizedHref = href.toLowerCase();

        if (
            (currentPage.includes("cinemas") &&
                normalizedHref.includes("cinemas")) ||
            (currentPage.includes("faq") &&
                normalizedHref.includes("faq")) ||
            (currentPage.includes("contact") &&
                normalizedHref.includes("contact")) ||
            (currentPage.includes("sign-in") &&
                normalizedHref.includes("sign-in"))
        ) {
            link.classList.add("active");
        }
    });

    // FAQ: EYNİ ANDA BİR SUAL AÇIQ QALSIN
    const faqItems = document.querySelectorAll(
        ".faq-item, .faq-list details"
    );

    faqItems.forEach(item => {
        const question = item.querySelector(
            ".faq-question, summary"
        );

        if (!question) return;

        question.addEventListener("click", event => {
            // <details> elementinin standart açılmasını saxla
            if (item.tagName.toLowerCase() === "details") {
                faqItems.forEach(other => {
                    if (other !== item && other.tagName.toLowerCase() === "details") {
                        other.open = false;
                    }
                });
                return;
            }

            const wasOpen = item.classList.contains("open");

            faqItems.forEach(other => {
                other.classList.remove("open");

                const answer = other.querySelector(".faq-answer");
                if (answer) answer.hidden = true;

                const otherQuestion = other.querySelector(".faq-question");
                if (otherQuestion) {
                    otherQuestion.setAttribute("aria-expanded", "false");
                }
            });

            if (!wasOpen) {
                item.classList.add("open");

                const answer = item.querySelector(".faq-answer");
                if (answer) answer.hidden = false;

                question.setAttribute("aria-expanded", "true");
            }
        });
    });

    // FORM MESAJI ÜÇÜN YARDIMÇI FUNKSİYA
    function showMessage(form, message, type) {
        let messageBox = form.querySelector(".form-message");

        if (!messageBox) {
            messageBox = document.createElement("div");
            messageBox.className = "form-message";
            messageBox.setAttribute("role", "status");
            form.appendChild(messageBox);
        }

        messageBox.textContent = message;
        messageBox.className = `form-message show ${type}`;
    }

    // ƏLAQƏ FORMASI
    const contactForm = document.querySelector(
        "#contact-form, .contact-form form, form[data-form='contact']"
    );

    if (contactForm) {
        contactForm.addEventListener("submit", event => {
            event.preventDefault();

            if (!contactForm.checkValidity()) {
                contactForm.reportValidity();
                return;
            }

            const name = contactForm.querySelector(
                '[name="name"], [name="fullname"]'
            );

            const email = contactForm.querySelector('[name="email"]');

            const message = contactForm.querySelector(
                '[name="message"], textarea'
            );

            if (
                !name?.value.trim() ||
                !email?.value.trim() ||
                !message?.value.trim()
            ) {
                showMessage(
                    contactForm,
                    "Zəhmət olmasa bütün vacib xanaları doldur.",
                    "error"
                );
                return;
            }

            showMessage(
                contactForm,
                "Forma yoxlamadan keçdi. Mesajın göndərilməsi üçün server bağlantısı lazımdır.",
                "success"
            );

            // Real göndəriş üçün server/API əlavə edilməlidir.
        });
    }

    // GİRİŞ FORMASI
    const loginForm = document.querySelector(
        "#login-form, .login-card form, form[data-form='login']"
    );

    if (loginForm) {
        loginForm.addEventListener("submit", event => {
            event.preventDefault();

            if (!loginForm.checkValidity()) {
                loginForm.reportValidity();
                return;
            }

            const email = loginForm.querySelector(
                '[name="email"], [type="email"]'
            );

            const password = loginForm.querySelector(
                '[name="password"], [type="password"]'
            );

            if (!email?.value.trim() || !password?.value) {
                showMessage(
                    loginForm,
                    "E-poçt və şifrəni daxil et.",
                    "error"
                );
                return;
            }

            showMessage(
                loginForm,
                "Forma hazırdır, amma həqiqi giriş üçün backend və ya autentifikasiya xidməti qoşulmalıdır.",
                "success"
            );

            // Bu demo kod parolu serverə göndərmir
            // və istifadəçi hesabı yaratmır.
        });
    }


    document.querySelectorAll("[data-toggle-password]").forEach(button => {
        button.addEventListener("click", () => {
            const passwordInput = document.querySelector(
                button.getAttribute("data-toggle-password")
            );

            if (!passwordInput) return;

            const showPassword = passwordInput.type === "password";
            passwordInput.type = showPassword ? "text" : "password";

            button.textContent = showPassword ? "Gizlət" : "Göstər";
        });
    });
});

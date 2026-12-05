const messages = {
  en: {
    captchaRequired: "Please complete the Captcha.",
    sending: "Sending...",
    unexpectedError: "An unexpected error occurred. Please try again."
  },
  ar: {
    captchaRequired: "يرجى إكمال الكابتشا.",
    sending: "جاري الإرسال...",
    unexpectedError: "حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى."
  },
  fr: {
    captchaRequired: "Veuillez compléter le Captcha.",
    sending: "Envoi en cours...",
    unexpectedError: "Une erreur inattendue s'est produite. Veuillez réessayer."
  },
  ru: {
    captchaRequired: "Пожалуйста, пройдите капчу.",
    sending: "Отправка...",
    unexpectedError: "Произошла непредвиденная ошибка. Пожалуйста, попробуйте еще раз."
  },
  bn: {
    captchaRequired: "অনুগ্রহ করে ক্যাপচা পূরণ করুন।",
    sending: "পাঠানো হচ্ছে...",
    unexpectedError: "একটি অপ্রত্যাশিত ত্রুটি ঘটেছে। অনুগ্রহ করে আবার চেষ্টা করুন।"
  }
};

const initializeEnquiryForm = () => {
  const modal = document.getElementById("formModal");
  const form = document.getElementById("consultantForm");
  const closeButton = document.getElementById("closeFormBtn");
  const formPanel = document.getElementById("consultantFormDemo");
  const successPanel = document.getElementById("consultantSuccessMessageDemo");
  const response = document.getElementById("consultantResponseDemo");
  let captchaWidgetId = null;
  let captchaWaitAttempts = 0;

  if (!modal || !form || !closeButton || form.dataset.initialized) return;
  form.dataset.initialized = "true";
  const submitButton = form.querySelector("[type='submit']");
  const lang = (form.dataset.lang && messages[form.dataset.lang]) ? form.dataset.lang : "en";
  const i18n = messages[lang];
  const initialSubmitText = submitButton.textContent || submitButton.value || "Submit";

  // Strict Input Validation
  const ageInput = form.querySelector("input[name='age']");
  if (ageInput) {
    ageInput.addEventListener("input", (e) => {
      e.target.value = e.target.value.replace(/\D/g, "").slice(0, 2);
    });
  }

  const mobileInput = form.querySelector("input[name='mobile']");
  if (mobileInput) {
    mobileInput.addEventListener("input", (e) => {
      e.target.value = e.target.value.replace(/[^0-9+\-() ]/g, "");
    });
  }

  const nameInput = form.querySelector("input[name='name']");
  if (nameInput) {
    nameInput.addEventListener("input", (e) => {
      e.target.value = e.target.value.replace(/[0-9<>]/g, "");
    });
  }

  const emailInput = form.querySelector("input[name='email']");
  if (emailInput) {
    emailInput.addEventListener("input", (e) => {
      e.target.value = e.target.value.replace(/[\s<>]/g, "");
    });
  }

  const messageInput = form.querySelector("textarea[name='message']");
  if (messageInput) {
    messageInput.addEventListener("input", (e) => {
      e.target.value = e.target.value.replace(/[<>]/g, "");
    });
  }

  // Define callbacks referenced in data-callback attributes to prevent JS errors
  window.captchaCompleted = function (token) {
    if (response && (response.textContent === i18n.captchaRequired || response.textContent === messages.en.captchaRequired)) {
      response.textContent = "";
    }
  };
  window.captchaExpired = function () {
    // Captcha expired handler
  };

  const renderCaptcha = () => {
    const captchaElement = form.querySelector(".g-recaptcha");
    if (!captchaElement || !window.grecaptcha || captchaWidgetId !== null) return;

    try {
      captchaWidgetId = grecaptcha.render(captchaElement, {
        sitekey: captchaElement.dataset.sitekey,
        callback: window.captchaCompleted,
        "expired-callback": window.captchaExpired,
        "error-callback": window.captchaExpired
      });
    } catch (e) {
      console.warn("reCAPTCHA render notice:", e);
    }
  };

  const waitForCaptcha = () => {
    if (captchaWidgetId !== null) return;
    if (window.grecaptcha) {
      grecaptcha.ready(renderCaptcha);
      return;
    }
    captchaWaitAttempts += 1;
    if (captchaWaitAttempts < 100) window.setTimeout(waitForCaptcha, 100);
  };

  waitForCaptcha();

  const closeModal = () => {
    modal.classList.remove("open");
    modal.hidden = true;
    document.body.classList.remove("form-modal-open");
  };

  closeButton.addEventListener("click", closeModal);
  modal.addEventListener("click", event => {
    if (event.target === modal) closeModal();
  });

  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && modal.classList.contains("open")) closeModal();
  });

  form.addEventListener("submit", async event => {
    event.preventDefault();
    response.textContent = "";

    if (!form.reportValidity()) return;

    let captcha = "";

    // 1. Try grecaptcha.getResponse with captchaWidgetId
    if (window.grecaptcha && captchaWidgetId !== null) {
      try {
        captcha = grecaptcha.getResponse(captchaWidgetId);
      } catch (e) {}
    }

    // 2. Try default grecaptcha.getResponse()
    if (!captcha && window.grecaptcha) {
      try {
        captcha = grecaptcha.getResponse();
      } catch (e) {}
    }

    // 3. Try reading g-recaptcha-response textarea value from form DOM
    if (!captcha) {
      const captchaInput = form.querySelector('[name="g-recaptcha-response"]');
      if (captchaInput && captchaInput.value) {
        captcha = captchaInput.value;
      }
    }

    // 4. Try reading from FormData
    if (!captcha) {
      const formDataCheck = new FormData(form);
      captcha = formDataCheck.get("g-recaptcha-response") || "";
    }

    if (!captcha) {
      response.textContent = i18n.captchaRequired;
      return;
    }

    const formData = new FormData(form);
    formData.set("g-recaptcha-response", captcha);
    submitButton.disabled = true;
    submitButton.value = i18n.sending;
    submitButton.textContent = i18n.sending;

    try {
      const result = await fetch("/includes/sendmail-newformat.php", {
        method: "POST",
        body: formData
      });
      const message = await result.text();

      if (!result.ok) {
        throw new Error(message || `Request failed with status ${result.status}.`);
      }

      if (message.trim() === "Message sent!") {
        formPanel.hidden = true;
        successPanel.hidden = false;
      } else {
        response.textContent = message;
      }
    } catch (error) {
      response.textContent = error.message || i18n.unexpectedError;
    } finally {
      submitButton.disabled = false;
      submitButton.value = initialSubmitText;
      submitButton.textContent = initialSubmitText;
    }
  });
};

document.addEventListener("click", event => {
  const trigger = event.target.closest?.(".openFormBtn");
  const modal = document.getElementById("formModal");
  const form = document.getElementById("consultantForm");
  const formPanel = document.getElementById("consultantFormDemo");
  const successPanel = document.getElementById("consultantSuccessMessageDemo");
  const response = document.getElementById("consultantResponseDemo");

  if (!trigger || !modal || !form) return;
  event.preventDefault();

  // Reset form panels back to initial state on modal open
  if (formPanel) formPanel.hidden = false;
  if (successPanel) successPanel.hidden = true;
  if (response) response.textContent = "";

  // Reset form inputs & reCAPTCHA
  form.reset();
  if (window.grecaptcha) {
    try { grecaptcha.reset(); } catch (e) {}
  }

  modal.hidden = false;
  modal.classList.add("open");
  document.body.classList.add("form-modal-open");
  if (form.elements.page) form.elements.page.value = window.location.href;
});

document.addEventListener("DOMContentLoaded", initializeEnquiryForm);
document.addEventListener("enquiryFormLoaded", initializeEnquiryForm);

(() => {
  const config = window.CAMISA10_CONFIG || {};
  const header = document.querySelector(".site-header");
  const hero = document.querySelector(".hero");
  const menuToggle = document.querySelector(".menu-toggle");
  const mobileMenu = document.querySelector("#menu-mobile");
  const modal = document.querySelector("#demo-modal");
  const waTriggers = document.querySelectorAll(".wa-trigger");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Header */
  const onScroll = () => {
    if (!header) return;
    header.classList.toggle("is-solid", window.scrollY > 18);
  };
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* Mobile menu */
  const setMenu = (open) => {
    if (!menuToggle || !mobileMenu) return;
    menuToggle.setAttribute("aria-expanded", String(open));
    menuToggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
    mobileMenu.hidden = !open;
    document.body.classList.toggle("menu-open", open);
  };

  menuToggle?.addEventListener("click", () => {
    setMenu(menuToggle.getAttribute("aria-expanded") !== "true");
  });

  mobileMenu?.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => setMenu(false));
  });

  /* Smooth anchors */
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", (event) => {
      const id = anchor.getAttribute("href");
      if (!id || id === "#") return;
      const target = document.querySelector(id);
      if (!target) return;
      event.preventDefault();
      target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
      history.pushState(null, "", id);
      setMenu(false);
    });
  });

  /* WhatsApp */
  const openModal = () => {
    if (!modal) return;
    modal.hidden = false;
    document.body.classList.add("menu-open");
    modal.querySelector(".demo-close")?.focus();
  };

  const closeModal = () => {
    if (!modal) return;
    modal.hidden = true;
    document.body.classList.remove("menu-open");
  };

  const openWhatsAppOrDemo = (customMessage) => {
    const number = String(config.WHATSAPP_NUMBER || "").replace(/\D/g, "");
    if (!number) {
      openModal();
      return;
    }
    const text = encodeURIComponent(customMessage || config.WHATSAPP_MESSAGE || "");
    window.open(`https://wa.me/${number}?text=${text}`, "_blank", "noopener,noreferrer");
  };

  waTriggers.forEach((el) => {
    el.addEventListener("click", (event) => {
      event.preventDefault();
      openWhatsAppOrDemo();
    });
  });

  /* Lead form (pais / responsáveis) */
  const leadForm = document.querySelector("#lead-form");
  leadForm?.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = new FormData(leadForm);
    const responsavel = String(data.get("responsavel") || "").trim();
    const whatsapp = String(data.get("whatsapp") || "").trim();
    const aluno = String(data.get("aluno") || "").trim();
    const idade = String(data.get("idade") || "").trim();

    if (!responsavel || !whatsapp || !aluno || !idade) {
      leadForm.reportValidity();
      return;
    }

    const message = [
      "Olá! Gostaria de saber mais sobre as vagas da Escola de Futebol Camisa 10 para janeiro de 2027.",
      "",
      `Responsável: ${responsavel}`,
      `WhatsApp: ${whatsapp}`,
      `Aluno(a): ${aluno}`,
      `Idade: ${idade}`,
    ].join("\n");

    openWhatsAppOrDemo(message);
  });

  modal?.querySelectorAll("[data-close-modal]").forEach((el) => {
    el.addEventListener("click", closeModal);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeModal();
      setMenu(false);
    }
  });

  /* Hero entrance */
  requestAnimationFrame(() => {
    hero?.classList.add("is-ready");
    hero?.querySelectorAll(".reveal-mask").forEach((el) => el.classList.add("is-visible"));
  });

  /* Reveals */
  const observe = (nodes, className = "is-visible") => {
    if (!nodes.length) return;
    if (reduceMotion || !("IntersectionObserver" in window)) {
      nodes.forEach((el) => el.classList.add(className));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add(className);
          io.unobserve(entry.target);
        });
      },
      { threshold: 0.18, rootMargin: "0px 0px -8% 0px" }
    );
    nodes.forEach((el) => io.observe(el));
  };

  observe([...document.querySelectorAll(".reveal, .reveal-photo")]);
  observe(
    [...document.querySelectorAll(".about .reveal-mask, .gallery .reveal-mask, .enroll .reveal-mask")]
  );

  /* Soft parallax */
  if (!reduceMotion) {
    const parallax = document.querySelector("[data-parallax]");
    if (parallax) {
      let ticking = false;
      window.addEventListener(
        "scroll",
        () => {
          if (ticking) return;
          ticking = true;
          requestAnimationFrame(() => {
            const y = Math.min(window.scrollY, window.innerHeight);
            parallax.style.transform = `scale(1.06) translate3d(0, ${y * 0.12}px, 0)`;
            ticking = false;
          });
        },
        { passive: true }
      );
    }
  }
})();

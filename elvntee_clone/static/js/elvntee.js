/* DRAVEN Storefront Interactions, Animations & Cart Drawer */
(() => {
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const currency = window.ELVN_CONFIG?.currencySymbol || '₹';

  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta) return meta.getAttribute('content');
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : '';
  }

  /* Toast Notification */
  let toastTimer = null;
  function showToast(message) {
    const toast = document.getElementById('draven-toast');
    const textEl = document.getElementById('draven-toast-text');
    if (!toast || !textEl) return;
    textEl.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('is-visible'), 2600);
  }

  /* 1. IntersectionObserver Scroll Reveals & Stat Counters */
  function initScrollReveals() {
    const reveals = document.querySelectorAll('.reveal, .reveal-left, .reveal-scale');
    if (reveals.length) {
      if (prefersReducedMotion || !('IntersectionObserver' in window)) {
        reveals.forEach((el) => el.classList.add('is-visible'));
      } else {
        const observer = new IntersectionObserver(
          (entries) => {
            entries.forEach((entry) => {
              if (entry.isIntersecting) {
                const delay = entry.target.getAttribute('data-delay');
                if (delay) entry.target.style.transitionDelay = `${delay}ms`;
                entry.target.classList.add('is-visible');
                observer.unobserve(entry.target);
              }
            });
          },
          { threshold: 0.1, rootMargin: '0px 0px -24px 0px' }
        );
        reveals.forEach((el) => observer.observe(el));
      }
    }

    // Animated stat counters
    const counters = document.querySelectorAll('[data-count-to]');
    if (counters.length && !prefersReducedMotion && 'IntersectionObserver' in window) {
      const countObs = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            const el = entry.target;
            const target = Number(el.dataset.countTo || 0);
            const suffix = el.dataset.countSuffix || '';
            const start = performance.now();
            const duration = 900;
            function tick(now) {
              const p = Math.min(1, (now - start) / duration);
              const eased = 1 - Math.pow(1 - p, 3);
              el.textContent = `${Math.round(target * eased)}${suffix}`;
              if (p < 1) requestAnimationFrame(tick);
            }
            requestAnimationFrame(tick);
            countObs.unobserve(el);
          });
        },
        { threshold: 0.4 }
      );
      counters.forEach((c) => countObs.observe(c));
    }
  }

  /* 2. Hero Parallax (0.5x), Scroll Progress Bar & Back-to-Top */
  function initScrollEffects() {
    const heroBg = document.getElementById('hero-parallax-bg');
    const progressEl = document.getElementById('scroll-progress');
    const backToTop = document.getElementById('back-to-top');
    const header = document.getElementById('site-header');

    let ticking = false;
    function onScroll() {
      const scrolled = window.scrollY;
      if (heroBg && !prefersReducedMotion && scrolled < window.innerHeight * 1.3) {
        heroBg.style.transform = `translate3d(0, ${scrolled * 0.5}px, 0) scale(1.08)`;
      }
      if (progressEl) {
        const docH = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docH > 0 ? Math.min(100, (scrolled / docH) * 100) : 0;
        progressEl.style.width = `${pct}%`;
      }
      if (backToTop) {
        backToTop.classList.toggle('opacity-0', scrolled < 420);
        backToTop.classList.toggle('pointer-events-none', scrolled < 420);
      }
      if (header) {
        header.classList.toggle('shadow-md', scrolled > 24);
      }
      ticking = false;
    }

    window.addEventListener(
      'scroll',
      () => {
        if (!ticking) {
          window.requestAnimationFrame(onScroll);
          ticking = true;
        }
      },
      { passive: true }
    );

    backToTop?.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion ? 'auto' : 'smooth' });
    });
  }

  /* 3. Button Ripple Effect */
  function initButtonRipples() {
    if (prefersReducedMotion) return;
    document.addEventListener('click', (e) => {
      const btn = e.target.closest('.btn-ripple');
      if (!btn) return;
      const rect = btn.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      const circle = document.createElement('span');
      circle.className = 'ripple-circle';
      circle.style.width = `${size}px`;
      circle.style.height = `${size}px`;
      circle.style.left = `${e.clientX - rect.left - size / 2}px`;
      circle.style.top = `${e.clientY - rect.top - size / 2}px`;
      btn.appendChild(circle);
      circle.addEventListener('animationend', () => circle.remove());
    });
  }

  /* 4. Cart Drawer & API Sync */
  const drawerRoot = document.getElementById('cart-drawer');
  const drawerItemsEl = document.getElementById('cart-drawer-items');
  const drawerSubtotalEl = document.getElementById('cart-drawer-subtotal');
  const drawerShippingTextEl = document.getElementById('cart-shipping-text');
  const drawerShippingBarEl = document.getElementById('cart-shipping-bar');
  const drawerFooterEl = document.getElementById('cart-drawer-footer');
  const cartBadgeEls = document.querySelectorAll('[data-cart-count]');

  function openCartDrawer() {
    if (!drawerRoot) return;
    drawerRoot.classList.remove('pointer-events-none');
    drawerRoot.classList.add('cart-drawer-open');
    document.body.classList.add('overflow-hidden');
  }

  function closeCartDrawer() {
    if (!drawerRoot) return;
    drawerRoot.classList.remove('cart-drawer-open');
    document.body.classList.remove('overflow-hidden');
    setTimeout(() => {
      if (!drawerRoot.classList.contains('cart-drawer-open')) {
        drawerRoot.classList.add('pointer-events-none');
      }
    }, 320);
  }

  function renderCart(cart) {
    cartBadgeEls.forEach((el) => {
      el.textContent = cart.total_items;
      el.classList.toggle('hidden', cart.total_items === 0);
    });

    if (drawerSubtotalEl) {
      drawerSubtotalEl.textContent = `${currency}${Number(cart.subtotal).toLocaleString('en-IN')}`;
    }

    if (drawerShippingTextEl && drawerShippingBarEl) {
      const threshold = Number(cart.free_shipping_threshold || 2999);
      const remaining = Number(cart.remaining_for_free_shipping || 0);
      const pct = Math.min(100, Math.round((Number(cart.subtotal) / threshold) * 100));
      drawerShippingBarEl.style.width = `${pct}%`;
      if (remaining <= 0 && cart.total_items > 0) {
        drawerShippingTextEl.innerHTML = `<span class="text-[#10B981] font-semibold">UNLOCKED:</span> FREE EXPRESS SHIPPING`;
      } else {
        drawerShippingTextEl.innerHTML = `ADD <span class="font-bold text-[#0B42ED]">${currency}${remaining.toLocaleString('en-IN')}</span> FOR FREE SHIPPING`;
      }
    }

    if (!drawerItemsEl) return;

    if (!cart.items || cart.items.length === 0) {
      drawerItemsEl.innerHTML = `
        <div class="flex flex-col items-center justify-center py-16 text-center px-6">
          <p class="font-heading font-bold uppercase tracking-wide text-sm mb-1">Your bag is empty</p>
          <p class="text-xs text-neutral-500 mb-6">Explore our latest heavyweight drops.</p>
          <a href="/collections/" class="px-6 py-3 bg-[#1A1A1A] text-white text-xs font-bold uppercase tracking-widest rounded-lg hover:bg-[#0B42ED] transition-colors">Shop Drops</a>
        </div>`;
      if (drawerFooterEl) drawerFooterEl.classList.add('hidden');
      return;
    }

    if (drawerFooterEl) drawerFooterEl.classList.remove('hidden');

    drawerItemsEl.innerHTML = cart.items
      .map(
        (item) => `
      <div class="flex gap-4 py-4 border-b border-neutral-200" data-cart-item-id="${item.id}">
        <a href="/collections/product/${item.product_slug}/" class="w-20 h-24 rounded-lg overflow-hidden bg-[#F0F0F0] shrink-0">
          <img src="${item.product_image}" alt="${item.product_title}" class="w-full h-full object-cover">
        </a>
        <div class="flex-1 min-w-0 flex flex-col justify-between">
          <div>
            <div class="flex justify-between items-start gap-2">
              <a href="/collections/product/${item.product_slug}/" class="font-heading font-semibold uppercase text-xs tracking-wide text-[#1A1A1A] hover:text-[#0B42ED] line-clamp-2">${item.product_title}</a>
              <button type="button" data-remove-item="${item.id}" class="text-neutral-400 hover:text-[#EF4444] text-xs p-1" aria-label="Remove item">✕</button>
            </div>
            <p class="text-[11px] uppercase tracking-wider text-neutral-500 mt-1">${item.size} · ${item.color}</p>
          </div>
          <div class="flex items-center justify-between mt-3">
            <div class="inline-flex items-center border border-neutral-300 rounded-lg bg-white">
              <button type="button" data-qty-delta="-1" data-item-id="${item.id}" data-current-qty="${item.quantity}" class="px-2.5 py-1 text-xs font-bold hover:bg-neutral-100">−</button>
              <span class="px-2.5 py-1 text-xs font-semibold">${item.quantity}</span>
              <button type="button" data-qty-delta="1" data-item-id="${item.id}" data-current-qty="${item.quantity}" class="px-2.5 py-1 text-xs font-bold hover:bg-neutral-100">+</button>
            </div>
            <span class="font-bold text-sm text-[#1A1A1A]">${currency}${Number(item.line_total).toLocaleString('en-IN')}</span>
          </div>
        </div>
      </div>`
      )
      .join('');
  }

  async function apiRequest(url, method = 'GET', body = null) {
    const options = {
      method,
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
      credentials: 'same-origin',
    };
    if (body !== null) options.body = JSON.stringify(body);
    const res = await fetch(url, options);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Request failed');
    return data;
  }

  async function addToCart({ productId, quantity = 1, size = 'M', color = 'Jet Black', openDrawer = true }) {
    const cart = await apiRequest('/api/cart/items/', 'POST', {
      product_id: productId,
      quantity,
      size,
      color,
    });
    renderCart(cart);
    showToast(`Added (${size}) to your bag`);
    if (openDrawer) openCartDrawer();
    return cart;
  }

  window.ELVNCart = { addToCart, openCartDrawer, closeCartDrawer, renderCart, showToast };

  function initCartInteractions() {
    document.querySelectorAll('[data-open-cart]').forEach((btn) => {
      btn.addEventListener('click', async () => {
        openCartDrawer();
        try {
          const cart = await apiRequest('/api/cart/');
          renderCart(cart);
        } catch (err) {
          console.error(err);
        }
      });
    });

    document.querySelectorAll('[data-close-cart]').forEach((btn) => btn.addEventListener('click', closeCartDrawer));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeCartDrawer(); });

    // Quick Add & Quick Size pills on Product Cards
    document.addEventListener('click', async (e) => {
      const quickBtn = e.target.closest('[data-quick-add], [data-quick-size]');
      if (!quickBtn) return;
      e.preventDefault();
      e.stopPropagation();

      const productId = Number(quickBtn.dataset.productId);
      const size = quickBtn.dataset.quickSize || quickBtn.dataset.defaultSize || 'L';
      const color = quickBtn.dataset.defaultColor || 'Jet Black';
      const originalText = quickBtn.textContent;
      quickBtn.disabled = true;
      quickBtn.textContent = '...';

      try {
        await addToCart({ productId, quantity: 1, size, color, openDrawer: true });
      } catch (err) {
        alert(err.message);
      } finally {
        quickBtn.disabled = false;
        quickBtn.textContent = originalText;
      }
    });

    if (drawerItemsEl) {
      drawerItemsEl.addEventListener('click', async (e) => {
        const qtyBtn = e.target.closest('[data-qty-delta]');
        if (qtyBtn) {
          const itemId = qtyBtn.dataset.itemId;
          const nextQty = Number(qtyBtn.dataset.currentQty) + Number(qtyBtn.dataset.qtyDelta);
          try {
            const cart = await apiRequest(`/api/cart/items/${itemId}/`, 'PATCH', { quantity: nextQty });
            renderCart(cart);
          } catch (err) {
            console.error(err);
          }
          return;
        }
        const removeBtn = e.target.closest('[data-remove-item]');
        if (removeBtn) {
          try {
            const cart = await apiRequest(`/api/cart/items/${removeBtn.dataset.removeItem}/`, 'DELETE');
            renderCart(cart);
          } catch (err) {
            console.error(err);
          }
        }
      });
    }
  }

  function initUIControls() {
    const mobileBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    mobileBtn?.addEventListener('click', () => mobileMenu?.classList.toggle('hidden'));

    document.querySelectorAll('[data-accordion-trigger]').forEach((trigger) => {
      trigger.addEventListener('click', () => {
        const item = trigger.closest('.accordion-item');
        if (!item) return;
        item.classList.toggle('is-open');
        const icon = trigger.querySelector('[data-accordion-icon]');
        if (icon) icon.textContent = item.classList.contains('is-open') ? '−' : '+';
      });
    });
  }

  function initFuturisticEffects() {
    if (prefersReducedMotion) return;

    // 1. Smooth ambient cursor spotlight
    const glow = document.getElementById('cyber-cursor-glow');
    if (glow && window.matchMedia('(pointer: fine)').matches) {
      let targetX = window.innerWidth / 2;
      let targetY = window.innerHeight / 2;
      let curX = targetX;
      let curY = targetY;

      window.addEventListener('mousemove', (e) => {
        targetX = e.clientX;
        targetY = e.clientY;
      }, { passive: true });

      function animateGlow() {
        curX += (targetX - curX) * 0.14;
        curY += (targetY - curY) * 0.14;
        glow.style.transform = `translate3d(${curX}px, ${curY}px, 0) translate(-50%, -50%)`;
        requestAnimationFrame(animateGlow);
      }
      requestAnimationFrame(animateGlow);
    }

    // 2. Subtle 3D perspective tilt on product & collection cards
    document.querySelectorAll('.product-card, .card-sheen').forEach((card) => {
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = (e.clientX - rect.left) / rect.width - 0.5;
        const y = (e.clientY - rect.top) / rect.height - 0.5;
        card.style.transform = `perspective(900px) rotateX(${(-y * 6).toFixed(2)}deg) rotateY(${(x * 6).toFixed(2)}deg) translateY(-6px)`;
      });
      card.addEventListener('mouseleave', () => {
        card.style.transform = '';
      });
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    initScrollReveals();
    initScrollEffects();
    initButtonRipples();
    initCartInteractions();
    initUIControls();
    initFuturisticEffects();
  });
})();

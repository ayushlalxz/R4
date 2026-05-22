/* ════════════════════════════════════════════════════════════
   R4 — Main JavaScript
════════════════════════════════════════════════════════════ */

'use strict';

// ─── Navbar scroll effect ────────────────────────────────────
const navbar = document.getElementById('navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 20);
  }, { passive: true });
}

// ─── Hamburger / mobile menu ─────────────────────────────────
const hamburger  = document.getElementById('hamburger');
const mobileMenu = document.getElementById('mobile-menu');
if (hamburger && mobileMenu) {
  hamburger.addEventListener('click', () => {
    mobileMenu.classList.toggle('open');
    const spans = hamburger.querySelectorAll('span');
    const open  = mobileMenu.classList.contains('open');
    spans[0].style.transform = open ? 'translateY(7px) rotate(45deg)' : '';
    spans[1].style.opacity   = open ? '0' : '';
    spans[2].style.transform = open ? 'translateY(-7px) rotate(-45deg)' : '';
  });
  // Close when clicking outside
  document.addEventListener('click', (e) => {
    if (!navbar.contains(e.target)) {
      mobileMenu.classList.remove('open');
      hamburger.querySelectorAll('span').forEach(s => {
        s.style.transform = '';
        s.style.opacity   = '';
      });
    }
  });
}

// ─── Toast notification ──────────────────────────────────────
function showToast(message, duration = 3000) {
  const toast = document.getElementById('toast');
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add('visible');
  setTimeout(() => toast.classList.remove('visible'), duration);
}

// ─── Update cart badge ────────────────────────────────────────
function updateBadge(count) {
  const badge = document.getElementById('cart-badge');
  if (!badge) return;
  badge.textContent = count;
  if (count > 0) {
    badge.classList.remove('hidden');
    badge.classList.add('pop');
    setTimeout(() => badge.classList.remove('pop'), 300);
  } else {
    badge.classList.add('hidden');
  }
}

// ─── Add to cart (product cards) ─────────────────────────────
function addToCart(productId, btn, quantity = 1) {
  if (btn) {
    btn.classList.add('loading');
    btn.textContent = '…';
  }

  fetch('/add-to-cart', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ product_id: productId, quantity: quantity })
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      showToast('✅ ' + (data.message || 'Added to cart!'));
      updateBadge(data.cart_count);
      if (btn) {
        btn.innerHTML = `
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <polyline points="20 6 9 17 4 12"/>
          </svg>
          Added!`;
        btn.style.background = 'var(--green)';
        btn.style.color = 'white';
        setTimeout(() => {
          btn.innerHTML = `
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/>
              <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>
            </svg>
            Add`;
          btn.style.background = '';
          btn.style.color      = '';
          btn.classList.remove('loading');
        }, 1800);
      }
    } else {
      if (data.redirect) {
        showToast('Please log in first 🔐');
        setTimeout(() => window.location.href = data.redirect, 1200);
      } else {
        showToast('❌ ' + (data.message || 'Error adding to cart'));
      }
      if (btn) {
        btn.innerHTML = `
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/>
            <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>
          </svg>
          Add`;
        btn.classList.remove('loading');
      }
    }
  })
  .catch(() => {
    showToast('❌ Network error. Please try again.');
    if (btn) {
      btn.textContent = 'Add';
      btn.classList.remove('loading');
    }
  });
}

// ─── Auto-dismiss flash messages ─────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(flash => {
    setTimeout(() => {
      flash.style.opacity    = '0';
      flash.style.transform  = 'translateX(20px)';
      flash.style.transition = 'all 0.4s ease';
      setTimeout(() => flash.remove(), 400);
    }, 4000);
  });
});

// ─── Intersection Observer — fade-in cards ───────────────────
document.addEventListener('DOMContentLoaded', () => {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => {
          entry.target.style.opacity   = '1';
          entry.target.style.transform = 'translateY(0)';
        }, i * 60);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.product-card, .cat-card, .stat-card').forEach(card => {
    card.style.opacity   = '0';
    card.style.transform = 'translateY(16px)';
    card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(card);
  });
});

// ─── Account helpers ─────────────────────────────────────────
function confirmDelete(message) {
  return window.confirm(message || 'Are you sure?');
}

function selectAddress(id) {
  document.querySelectorAll('.checkout-address-card').forEach(c => c.classList.remove('selected'));
  const card = document.getElementById('addr-card-' + id);
  if (card) {
    card.classList.add('selected');
    const radio = card.querySelector('input[type=radio]');
    if (radio) radio.checked = true;
  }
}

function selectPayment(method) {
  ['cod', 'upi', 'card'].forEach(m => {
    const el = document.getElementById('pay-' + m);
    if (el) {
      el.classList.remove('selected');
      const r = el.querySelector('input[type=radio]');
      if (r) r.checked = false;
    }
  });
  const chosen = document.getElementById('pay-' + method);
  if (chosen) {
    chosen.classList.add('selected');
    const r = chosen.querySelector('input[type=radio]');
    if (r) r.checked = true;
  }
  const upi  = document.getElementById('upi-form');
  const card = document.getElementById('card-form');
  if (upi)  upi.style.display  = method === 'upi'  ? 'block' : 'none';
  if (card) card.style.display = method === 'card' ? 'block' : 'none';
}

function validateCheckout() {
  const selected = document.querySelector('input[name="address_id"]:checked');
  if (!selected) {
    showToast('Please select a delivery address.');
    return false;
  }
  return true;
}

// ─── Cancel Order inline confirmation ────────────────────────
function confirmCancel() {
  const trigger = document.getElementById('cancel-trigger');
  const box     = document.getElementById('cancel-confirm');
  if (!trigger || !box) return;
  const isShowing = box.style.display !== 'none';
  trigger.style.display = isShowing ? 'inline-flex' : 'none';
  box.style.display     = isShowing ? 'none' : 'block';
}

// ─── Razorpay UPI payment integration ────────────────────────
function initRazorpay() {
  // Guard: only run when UPI is the selected payment method
  const upiRadio = document.querySelector('input[name="payment_method"][value="upi"]');
  if (!upiRadio || !upiRadio.checked) {
    showToast('Please select UPI as the payment method first.');
    return;
  }

  // Validate address selection before opening Razorpay
  const selectedAddr = document.querySelector('input[name="address_id"]:checked');
  if (!selectedAddr) {
    showToast('Please select a delivery address first.');
    return;
  }

  // Show the processing overlay while creating the Razorpay order server-side
  const overlay = document.getElementById('payment-processing');
  if (overlay) overlay.style.display = 'flex';

  fetch('/create-razorpay-order', {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({})
  })
  .then(r => r.json())
  .then(data => {
    if (overlay) overlay.style.display = 'none';

    if (!data.success) {
      showToast('Could not initiate payment: ' + (data.error || 'Unknown error.'));
      return;
    }

    const options = {
      key:         data.key_id,
      amount:      data.amount,
      currency:    data.currency || 'INR',
      name:        'R4 Natural Products',
      description: 'Order Payment',
      order_id:    data.razorpay_order_id,
      theme:       { color: '#3D6B4F' },

      handler: function (response) {
        // Payment authorised — verify signature server-side before placing order
        if (overlay) overlay.style.display = 'flex';

        fetch('/verify-razorpay-payment', {
          method:  'POST',
          headers: { 'Content-Type': 'application/json' },
          body:    JSON.stringify({
            razorpay_payment_id: response.razorpay_payment_id,
            razorpay_order_id:   response.razorpay_order_id,
            razorpay_signature:  response.razorpay_signature,
            address_id:          document.querySelector('input[name="address_id"]:checked')?.value
          })
        })
        .then(r => r.json())
        .then(result => {
          if (overlay) overlay.style.display = 'none';
          if (result.success) {
            window.location.href = result.redirect;
          } else {
            showToast('Payment failed. ' + (result.error || 'Please try again.'));
          }
        })
        .catch(() => {
          if (overlay) overlay.style.display = 'none';
          showToast('Payment failed. Please try again.');
        });
      },

      modal: {
        ondismiss: function () {
          showToast('Payment cancelled. Your order was not placed.');
        }
      }
    };

    if (typeof Razorpay === 'undefined') {
      showToast('Razorpay could not be loaded. Check your internet connection.');
      return;
    }
    const rzp = new Razorpay(options);
    rzp.open();
  })
  .catch(() => {
    if (overlay) overlay.style.display = 'none';
    showToast('Could not initiate payment. Please try again.');
  });
}

// ─── Hero search — live hint (cosmetic) ──────────────────────
const searchInput = document.querySelector('.search-input');
if (searchInput) {
  const hints = [
    'mustard oil, sattu, wheat atta…',
    'cold-pressed coconut oil…',
    'roasted chana sattu…',
    'stone-ground jowar atta…',
    'groundnut oil, bajra flour…',
  ];
  let hintIndex = 0;
  setInterval(() => {
    hintIndex = (hintIndex + 1) % hints.length;
    searchInput.setAttribute('placeholder', 'Search for ' + hints[hintIndex]);
  }, 3500);
}

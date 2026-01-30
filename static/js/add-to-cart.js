/**
 * Gladius Add to Cart - Optimized AJAX Handler
 */

(function ($) {
    'use strict';

    // Debounce function to prevent rapid clicks and preserve context
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const context = this;
            const later = () => {
                clearTimeout(timeout);
                func.apply(context, args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    // Get CSRF Token from cookie
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Show alert notification
    function showAlert(message, type = 'success') {
        const alertClass = type === 'success' ? 'alert-success' : 'alert-error';
        const alertHtml = `
            <div class="alert-container ajax-alert">
                <div class="alert ${alertClass}">
                    ${message}
                </div>
            </div>
        `;

        // Check for specific placeholder first, then body
        const $placeholder = $('#alert-placeholder');
        if ($placeholder.length) {
            $placeholder.html(alertHtml);
            setTimeout(() => $placeholder.empty(), 5000);
        } else {
            $('.ajax-alert').remove();
            $('body').append(alertHtml);
            setTimeout(() => $('.ajax-alert').remove(), 5000);
        }
    }

    // Update cart count in header
    function updateCartCount(count) {
        // Desktop and Mobile badges
        const $badges = $('.cart-badge, .cart.for-buy span');
        if ($badges.length) {
            $badges.text(count);
            // If it was hidden, show it
            $badges.show();
        } else {
            // If no badge exists, we might need to create it inside the cart icon link
            const $cartLink = $('a[href*="cart"]');
            if ($cartLink.length) {
                $cartLink.append(`<span class="cart-badge">${count}</span>`);
            }
        }
    }

    // Add to cart handler
    function handleAddToCart(e) {
        if (e) e.preventDefault();

        const $form = $(this);
        const $button = $form.find('button[type="submit"]');
        const originalText = $button.text();
        const url = $form.attr('action') || window.location.pathname;

        // Disable button and show loading state
        $button.prop('disabled', true).text('Goşulýar...');

        // Get form data
        const formData = $form.serialize();

        $.ajax({
            url: url,
            type: 'POST',
            data: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')
            },
            success: function (response) {
                if (response.success) {
                    showAlert(response.message, 'success');

                    // Update cart count if provided
                    if (response.cart_count !== undefined) {
                        updateCartCount(response.cart_count);
                    }
                } else {
                    showAlert(response.message, 'error');
                }
            },
            error: function (xhr, status, error) {
                console.error('Add to cart error:', status, error);
                showAlert('Ýalňyşlyk ýüze çykdy. Täzeden synanyşyň.', 'error');
            },
            complete: function () {
                // Restore button state
                $button.prop('disabled', false).text(originalText);
            }
        });
    }

    // Remove from cart handler
    function handleRemoveFromCart(e) {
        e.preventDefault();

        const $link = $(this);
        const url = $link.attr('href');
        // Updated selector to match .bag-item
        const $cartItem = $link.closest('.bag-item, .main, .cart-item-container');
        const $divider = $cartItem.next('.bag-item-divider');

        // Optimistic UI - fade out immediately
        $cartItem.css('opacity', '0.5');

        $.ajax({
            url: url,
            type: 'GET',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            },
            success: function (response) {
                if (response.success) {
                    // Remove item and divider from DOM with animation
                    $cartItem.slideUp(300, function () {
                        $(this).remove();
                        $divider.remove();

                        // Check if cart is empty after removal
                        if ($('.bag-item, .main, .cart-item-container').length === 0) {
                            location.reload();
                        }
                    });

                    showAlert(response.message, 'success');

                    // Update totals if on cart page (matching .summary-line-value)
                    if (response.total_price !== undefined) {
                        $('.summary-line-value, .total-price').text(response.total_price + ' m.');
                    }
                    if (response.cart_count !== undefined) {
                        updateCartCount(response.cart_count);
                        // Also update the bag-item-count text if it exists
                        $('.bag-item-count').text(response.cart_count + ' haryt');
                    }
                } else {
                    $cartItem.css('opacity', '1');
                    showAlert(response.message || 'Aýyrmakda ýalňyşlyk ýüze çykdy', 'error');
                }
            },
            error: function () {
                $cartItem.css('opacity', '1');
                showAlert('Ýalňyşlyk ýüze çykdy. Täzeden synanyşyň.', 'error');
            }
        });
    }

    // Initialize
    $(document).ready(function () {
        // Add to cart forms - using delegated event for better support
        $(document).on('submit', '#add-to-cart-form, form[action*="cart/add"]', debounce(handleAddToCart, 300));

        // Remove from cart links
        $(document).on('click', '.remove-item-cart, [data-remove-cart]', handleRemoveFromCart);
    });

    // Expose globally
    window.GladiusCart = {
        showAlert: showAlert,
        updateCartCount: updateCartCount
    };

})(jQuery);

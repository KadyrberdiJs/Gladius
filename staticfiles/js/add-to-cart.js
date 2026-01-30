/**
 * Gladius Add to Cart - Optimized AJAX Handler
 * 
 * Features:
 * - AJAX cart operations (no page reload)
 * - Optimistic UI updates
 * - Loading states
 * - Error handling with retry
 * - Cart count updates
 */

(function ($) {
    'use strict';

    // Debounce function to prevent rapid clicks
    function debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    // Show toast notification
    function showToast(message, type = 'success') {
        // Remove existing alerts
        $('.ajax-alert').remove();

        const alertClass = type === 'success' ? 'alert-success' : 'alert-error';
        const toast = $(`
            <div class="alert-container ajax-alert">
                <div class="alert ${alertClass}">
                    ${message}
                </div>
            </div>
        `);

        $('body').append(toast);

        // Auto-remove after animation
        setTimeout(() => toast.remove(), 5000);
    }

    // Update cart count in header
    function updateCartCount(count) {
        const cartSpan = $('.cart.for-buy span, .icon-clipboard + span');
        if (cartSpan.length) {
            cartSpan.text(`( ${count} )`);
        }
    }

    // Add to cart handler
    function handleAddToCart(e) {
        e.preventDefault();

        const $form = $(this);
        const $button = $form.find('button[type="submit"]');
        const originalText = $button.text();
        const url = $form.attr('action');

        // Disable button and show loading state
        $button.prop('disabled', true).text('Добавление...');

        // Get form data
        const formData = $form.serialize();

        $.ajax({
            url: url,
            type: 'POST',
            data: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            },
            success: function (response) {
                if (response.success) {
                    showToast(response.message, 'success');

                    // Update cart count if provided
                    if (response.cart_count !== undefined) {
                        updateCartCount(response.cart_count);
                    } else {
                        // Increment by quantity added
                        const currentCount = parseInt($('.cart.for-buy span').text().replace(/[()]/g, '').trim()) || 0;
                        const quantity = parseInt($form.find('[name="quantity"]').val()) || 1;
                        updateCartCount(currentCount + quantity);
                    }
                } else {
                    showToast(response.message, 'error');
                }
            },
            error: function (xhr, status, error) {
                console.error('Add to cart error:', error);
                showToast('Произошла ошибка. Попробуйте снова.', 'error');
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
        const $cartItem = $link.closest('.main'); // Adjust selector based on your cart item container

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
                    // Remove item from DOM with animation
                    $cartItem.slideUp(300, function () {
                        $(this).remove();

                        // Check if cart is empty
                        if ($('.main').length === 0) {
                            location.reload(); // Reload to show empty cart message
                        }
                    });

                    showToast(response.message, 'success');

                    // Update totals if on cart page
                    if (response.total_price !== undefined) {
                        $('.total-price').text(response.total_price + ' m.');
                    }
                    if (response.total_items !== undefined) {
                        updateCartCount(response.total_items);
                    }
                } else {
                    $cartItem.css('opacity', '1');
                    showToast(response.message || 'Ошибка удаления', 'error');
                }
            },
            error: function () {
                $cartItem.css('opacity', '1');
                showToast('Произошла ошибка. Попробуйте снова.', 'error');
            }
        });
    }

    // Initialize on document ready
    $(document).ready(function () {
        // Add to cart forms
        $(document).on('submit', 'form[action*="add-to-cart"], form[action*="cart/add"]', debounce(handleAddToCart, 300));

        // Remove from cart links
        $(document).on('click', '.remove-item-cart, [data-remove-cart]', handleRemoveFromCart);
    });

    // Expose functions globally if needed
    window.GladiusCart = {
        showToast: showToast,
        updateCartCount: updateCartCount
    };

})(jQuery);

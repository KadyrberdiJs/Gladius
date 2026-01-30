/**
 * Gladius Lazy Loading - Image & Performance Optimization
 * 
 * Features:
 * - Native lazy loading with fallback
 * - Intersection Observer for visibility detection
 * - Placeholder blur effect
 * - WebP detection and fallback
 */

(function () {
    'use strict';

    // Check for native lazy loading support
    const supportsLazyLoading = 'loading' in HTMLImageElement.prototype;

    // Check for WebP support
    function checkWebPSupport(callback) {
        const webP = new Image();
        webP.onload = webP.onerror = function () {
            callback(webP.height === 2);
        };
        webP.src = 'data:image/webp;base64,UklGRjoAAABXRUJQVlA4IC4AAACyAgCdASoCAAIALmk0mk0iIiIiIgBoSygABc6WWgAA/veff/0PP8bA//LwYAAA';
    }

    // Initialize lazy loading
    function initLazyLoading() {
        const lazyImages = document.querySelectorAll('img[data-src], img.lazy');

        if (!lazyImages.length) return;

        // Use native lazy loading if supported
        if (supportsLazyLoading) {
            lazyImages.forEach(img => {
                if (img.dataset.src) {
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                }
                img.loading = 'lazy';
                img.classList.remove('lazy');
                img.classList.add('lazy-loaded');
            });
            return;
        }

        // Fallback: Intersection Observer
        if ('IntersectionObserver' in window) {
            const imageObserver = new IntersectionObserver((entries, observer) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        loadImage(img);
                        observer.unobserve(img);
                    }
                });
            }, {
                rootMargin: '50px 0px',  // Start loading 50px before visible
                threshold: 0.01
            });

            lazyImages.forEach(img => imageObserver.observe(img));
        } else {
            // Ultimate fallback: Load all images immediately
            lazyImages.forEach(loadImage);
        }
    }

    // Load a single image
    function loadImage(img) {
        const src = img.dataset.src;
        if (!src) return;

        // Create new image to preload
        const newImg = new Image();
        newImg.onload = function () {
            img.src = src;
            img.classList.remove('lazy');
            img.classList.add('lazy-loaded');
            img.removeAttribute('data-src');
        };
        newImg.onerror = function () {
            // Fallback to original src if data-src fails
            console.warn('Failed to load image:', src);
            img.classList.add('lazy-error');
        };
        newImg.src = src;
    }

    // Add CSS for lazy loading states
    function addLazyStyles() {
        const style = document.createElement('style');
        style.textContent = `
            img.lazy {
                opacity: 0;
                transition: opacity 0.3s ease-in;
            }
            
            img.lazy-loaded {
                opacity: 1;
            }
            
            img.lazy-error {
                opacity: 0.5;
                filter: grayscale(100%);
            }
            
            /* Placeholder background while loading */
            .product-image-container img.lazy,
            figure img.lazy {
                background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
                background-size: 200% 100%;
                animation: shimmer 1.5s infinite;
            }
            
            @keyframes shimmer {
                0% { background-position: 200% 0; }
                100% { background-position: -200% 0; }
            }
        `;
        document.head.appendChild(style);
    }

    // Preload critical images (above-the-fold)
    function preloadCriticalImages() {
        const criticalImages = document.querySelectorAll('img[data-priority="high"], .banner-image');
        criticalImages.forEach(img => {
            if (img.dataset.src) {
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
            }
            img.loading = 'eager';
        });
    }

    // Initialize on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function () {
            addLazyStyles();
            preloadCriticalImages();
            initLazyLoading();
        });
    } else {
        addLazyStyles();
        preloadCriticalImages();
        initLazyLoading();
    }

    // Re-initialize on dynamic content (AJAX)
    window.GladiusLazy = {
        init: initLazyLoading,
        load: loadImage
    };

})();

(function ($) {

  "use strict";

  const tabs = document.querySelectorAll('[data-tab-target]')
  const tabContents = document.querySelectorAll('[data-tab-content]')

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const target = document.querySelector(tab.dataset.tabTarget)
      tabContents.forEach(tabContent => {
        tabContent.classList.remove('active')
      })
      tabs.forEach(tab => {
        tab.classList.remove('active')
      })
      tab.classList.add('active')
      target.classList.add('active')
    })
  });

  // Responsive Navigation with Button

  const hamburger = document.querySelector(".hamburger");
  const navMenu = document.querySelector(".menu-list");

  if (hamburger && navMenu) {
    hamburger.addEventListener("click", mobileMenu);

    function mobileMenu() {
      hamburger.classList.toggle("active");
      navMenu.classList.toggle("responsive");
    }

    const navLink = document.querySelectorAll(".nav-link");

    navLink.forEach(n => n.addEventListener("click", closeMenu));

    function closeMenu() {
      hamburger.classList.remove("active");
      navMenu.classList.remove("responsive");
    }
  }

  var initScrollNav = function () {
    var scroll = $(window).scrollTop();

    // if (scroll >= 200) {
    //   $('#header').addClass("fixed-top");
    // }else{
    //   $('#header').removeClass("fixed-top");
    // }
  }

  $(window).scroll(function () {
    initScrollNav();
  });

  $(document).ready(function () {
    initScrollNav();

    // Check if Chocolat exists
    if (typeof Chocolat !== 'undefined') {
      const imageLinks = document.querySelectorAll('.image-link');
      if (imageLinks.length > 0) {
        Chocolat(imageLinks, {
          imageSize: 'contain',
          loop: true,
        })
      }
    }

    $('#header-wrap').on('click', '.search-toggle', function (e) {
      var selector = $(this).data('selector');

      $(selector).toggleClass('show').find('.search-input').focus();
      $(this).toggleClass('active');

      e.preventDefault();
    });


    // close when click off of container
    $(document).on('click touchstart', function (e) {
      if (!$(e.target).is('.search-toggle, .search-toggle *, #header-wrap, #header-wrap *')) {
        $('.search-toggle').removeClass('active');
        $('#header-wrap').removeClass('show');
      }
    });

    if ($.fn.slick) {
      $('.main-slider').slick({
        autoplay: false,
        autoplaySpeed: 4000,
        fade: true,
        dots: true,
        prevArrow: $('.prev'),
        nextArrow: $('.next'),
      });

      $('.product-grid').slick({
        slidesToShow: 4,
        slidesToScroll: 1,
        autoplay: false,
        autoplaySpeed: 2000,
        dots: true,
        arrows: false,
        responsive: [
          {
            breakpoint: 1400,
            settings: {
              slidesToShow: 3,
              slidesToScroll: 1
            }
          },
          {
            breakpoint: 999,
            settings: {
              slidesToShow: 2,
              slidesToScroll: 1
            }
          },
          {
            breakpoint: 660,
            settings: {
              slidesToShow: 1,
              slidesToScroll: 1
            }
          }
        ]
      });
    }

    if (typeof AOS !== 'undefined') {
      AOS.init({
        duration: 1200,
        once: true,
      })
    }

    // StellarNav is likely not needed with new header, but keeping it safe
    if (jQuery('.stellarnav').length > 0 && $.fn.stellarNav) {
      jQuery('.stellarnav').stellarNav({
        theme: 'plain',
        closingDelay: 250,
        // mobileMode: false,
      });
    }

  }); // End of a document


})(jQuery);

// This JavaScript code listens for changes to the dropdown
const sortSelect = document.getElementById('sortSelect');
if (sortSelect) {
  sortSelect.addEventListener('change', function () {
    // When someone selects a different option, automatically submit the form
    document.getElementById('sortForm').submit();
  });
}

/* Search Overlay Logic */
const searchOverlay = document.getElementById('search-overlay');
const searchCloseBtn = document.getElementById('search-close-btn');
const searchInput = document.querySelector('.search-input-full');

// We use delegation or direct attachment. We added .search-trigger class to icons
const searchTriggers = document.querySelectorAll('.search-trigger');

function openSearch(e) {
  if (e) e.preventDefault();
  if (searchOverlay) {
    searchOverlay.style.display = 'flex';
    // forced reflow for transition
    void searchOverlay.offsetWidth;
    searchOverlay.classList.add('active');
    if (searchInput) setTimeout(() => searchInput.focus(), 100);
  }
}

function closeSearch() {
  if (searchOverlay) {
    searchOverlay.classList.remove('active');
    setTimeout(() => {
      searchOverlay.style.display = 'none';
    }, 300);
  }
}

if (searchTriggers) {
  searchTriggers.forEach(trigger => {
    trigger.addEventListener('click', openSearch);
  });
}

if (searchCloseBtn) {
  searchCloseBtn.addEventListener('click', closeSearch);
}

// Close on background click
if (searchOverlay) {
  searchOverlay.addEventListener('click', function (e) {
    if (e.target === searchOverlay) {
      closeSearch();
    }
  });

  // Close on Escape key
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && searchOverlay.classList.contains('active')) {
      closeSearch();
    }
  });
}


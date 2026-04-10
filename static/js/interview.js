document.addEventListener('DOMContentLoaded', () => {
  // Smooth accordion interactions
  const accordionHeaders = document.querySelectorAll('.accordion-header');
  
  accordionHeaders.forEach(header => {
    header.addEventListener('click', (e) => {
      const accordion = header.parentElement;
      const isActive = accordion.classList.contains('active');
      
      // Close all other accordions smoothly
      document.querySelectorAll('.accordion.active').forEach(item => {
        if (item !== accordion) {
          item.classList.remove('active');
        }
      });
      
      // Toggle current accordion
      accordion.classList.toggle('active');
      
      // Add ripple effect on click
      const ripple = document.createElement('div');
      ripple.style.position = 'absolute';
      ripple.style.borderRadius = '50%';
      ripple.style.background = 'rgba(124, 58, 237, 0.5)';
      ripple.style.width = '40px';
      ripple.style.height = '40px';
      ripple.style.animation = 'ripple 0.6s ease-out forwards';
      ripple.style.pointerEvents = 'none';
      
      // Position ripple at click point
      const rect = header.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      ripple.style.left = (x - 20) + 'px';
      ripple.style.top = (y - 20) + 'px';
      
      // Add ripple animation key if not exists
      if (!document.querySelector('style[data-ripple-animation]')) {
        const style = document.createElement('style');
        style.setAttribute('data-ripple-animation', 'true');
        style.textContent = `
          @keyframes ripple {
            to {
              width: 200px;
              height: 200px;
              opacity: 0;
              transform: translate(-50%, -50%);
            }
          }
        `;
        document.head.appendChild(style);
      }
      
      header.style.position = 'relative';
      header.style.overflow = 'hidden';
      header.appendChild(ripple);
      
      setTimeout(() => ripple.remove(), 600);
    });
  });

  // Smooth page load animations
  const animateOnScroll = () => {
    const elements = document.querySelectorAll('[data-animate]');
    
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.animation = 'fadeInUp 0.6s ease-out forwards';
          observer.unobserve(entry.target);
        }
      });
    }, {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    });
    
    elements.forEach(el => observer.observe(el));
  };

  // Add smooth scroll behavior
  window.addEventListener('load', () => {
    animateOnScroll();
    
    // Fade in header
    const header = document.querySelector('.header');
    if (header) {
      header.style.animation = 'fadeInDown 0.6s ease-out';
    }
  });

  // Add hover scale effect to section titles
  const sectionTitles = document.querySelectorAll('.section-title');
  sectionTitles.forEach(title => {
    title.addEventListener('mouseenter', function() {
      this.style.transform = 'translateY(-2px) scale(1.02)';
    });
    
    title.addEventListener('mouseleave', function() {
      this.style.transform = 'translateY(0) scale(1)';
    });
  });

  // Add keyframe animations for smooth entrance
  const style = document.createElement('style');
  style.textContent = `
    @keyframes fadeInUp {
      from {
        opacity: 0;
        transform: translateY(20px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
    
    @keyframes fadeInDown {
      from {
        opacity: 0;
        transform: translateY(-20px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
  `;
  document.head.appendChild(style);

  // Add smooth focus states
  document.querySelectorAll('input, select, button').forEach(element => {
    element.addEventListener('focus', function() {
      this.style.transition = 'all 0.25s cubic-bezier(0.4, 0, 0.2, 1)';
    });
  });
});

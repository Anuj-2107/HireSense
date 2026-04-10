document.addEventListener("DOMContentLoaded", () => {
  // Smooth scroll behavior
  document.documentElement.style.scrollBehavior = 'smooth';

  // Add fade-in animation to page elements
  const addFadeInObserver = () => {
    const fadeElements = document.querySelectorAll('[data-animate]');
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.animation = 'fadeInUp 0.6s ease-out forwards';
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    
    fadeElements.forEach(el => observer.observe(el));
  };
  
  addFadeInObserver();

  const gaugeCircles = document.querySelectorAll(".score-circle");
  const CIRCUMFERENCE = 339;
  const DURATION = 2000;
  const SHOW_NUMBER_AT = 0.05;

  const interpolateColor = (color1, color2, ratio) => {
    const hex2rgb = (hex) => {
      const r = parseInt(hex.slice(1, 3), 16);
      const g = parseInt(hex.slice(3, 5), 16);
      const b = parseInt(hex.slice(5, 7), 16);
      return [r, g, b];
    };

    const rgb2hex = (r, g, b) => {
      return "#" + [r, g, b].map(x => {
        const hex = Math.round(x).toString(16);
        return hex.length === 1 ? "0" + hex : hex;
      }).join("").toUpperCase();
    };

    const [r1, g1, b1] = hex2rgb(color1);
    const [r2, g2, b2] = hex2rgb(color2);

    const r = r1 + (r2 - r1) * ratio;
    const g = g1 + (g2 - g1) * ratio;
    const b = b1 + (b2 - b1) * ratio;

    return rgb2hex(r, g, b);
  };

  const getColorForPercentage = (percentage) => {
    if (percentage <= 25) {
      const ratio = percentage / 25;
      return interpolateColor("#0f172a", "#1e3a8a", ratio);
    } else if (percentage <= 50) {
      const ratio = (percentage - 25) / 25;
      return interpolateColor("#1e3a8a", "#1e40af", ratio);
    } else if (percentage <= 75) {
      const ratio = (percentage - 50) / 25;
      return interpolateColor("#1e40af", "#2563eb", ratio);
    } else {
      return "#3b82f6";
    }
  };

  const easeOutQuart = (t) => {
    const invT = 1 - t;
    return 1 - invT * invT * invT * invT;
  };

  gaugeCircles.forEach(gaugeElement => {
    const circle = gaugeElement.querySelector(".progress-ring");
    const scoreNumber = gaugeElement.querySelector(".score-number");
    const containerElement = gaugeElement.querySelector(".circle-container");
    const targetScore = parseInt(gaugeElement.getAttribute("data-score")) || 80;
    
    if (!circle || !scoreNumber || !containerElement) return;

    let isAnimating = false;

    const animate = () => {
      if (isAnimating) return;
      isAnimating = true;

      circle.style.strokeDashoffset = CIRCUMFERENCE;
      circle.classList.add("animating");
      scoreNumber.textContent = "0%";
      scoreNumber.classList.remove("complete", "showing");
      circle.style.stroke = "#0f172a";

      const startTime = performance.now();
      let numberShown = false;

      const animateFrame = (time) => {
        const elapsed = time - startTime;
        const progress = Math.min(1, elapsed / DURATION);
        const eased = easeOutQuart(progress);

        if (!numberShown && progress > SHOW_NUMBER_AT) {
          numberShown = true;
          scoreNumber.classList.add("showing");
        }

        const currentScore = Math.round(eased * targetScore);
        scoreNumber.textContent = currentScore + "%";
        
        const fillAmount = eased * targetScore / 100;
        circle.style.strokeDashoffset = CIRCUMFERENCE * (1 - fillAmount);
        
        const dynamicColor = getColorForPercentage(currentScore);
        circle.style.stroke = dynamicColor;

        if (progress < 1) {
          requestAnimationFrame(animateFrame);
        } else {
          scoreNumber.textContent = targetScore + "%";
          circle.classList.remove("animating");
          scoreNumber.classList.add("complete");
          const finalColor = getColorForPercentage(targetScore);
          circle.style.stroke = finalColor;
          isAnimating = false;
        }
      };

      requestAnimationFrame(animateFrame);
    };

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && !isAnimating) {
          animate();
          observer.unobserve(containerElement);
        }
      },
      { threshold: 0.5 }
    );

    observer.observe(containerElement);
  });

  const reveals = document.querySelectorAll(".reveal");
  const revealObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add("active");
      } else {
        entry.target.classList.remove("active");
      }
    });
  }, { threshold: 0.3 });
  reveals.forEach(el => revealObserver.observe(el));

  const depthFills = document.querySelectorAll(".depth-fill");

  depthFills.forEach(fill => {
    const value = fill.getAttribute("data-value");
    const metersObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          fill.style.width = value + "%";
        } else {
          fill.style.width = "0%";
        }
      });
    }, { threshold: 0.5 });

    metersObserver.observe(fill);
  });

  const pieChartEditorial = document.querySelector(".pie-chart-editorial");
  const pieSlicesClean = document.querySelectorAll(".pie-slice-clean");
  const piePcts = document.querySelectorAll(".pie-percent-clean");
  
  if (pieChartEditorial && pieSlicesClean.length > 0) {
    let loopId = null;
    
    const resetPieChartAnimations = () => {
      pieSlicesClean.forEach(slice => {
        slice.style.animation = 'none';
        slice.offsetHeight;
      });
      piePcts.forEach(pct => {
        pct.style.animation = 'none';
        pct.offsetHeight;
      });
      
      setTimeout(() => {
        pieSlicesClean.forEach((slice, idx) => {
          const delayMap = ['0ms', '200ms', '400ms'];
          slice.style.animation = `slicePopIn 0.8s cubic-bezier(0.34,1.56,0.64,1) ${delayMap[idx]} forwards`;
        });
        piePcts.forEach((pct, idx) => {
          const delayMap = ['600ms', '800ms', '1000ms'];
          pct.style.animation = `percentFadeIn 0.6s ease-out ${delayMap[idx]} forwards`;
        });
      }, 50);
      
      loopId = setTimeout(resetPieChartAnimations, 2300);
    };
    
    const pieEditorialObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          resetPieChartAnimations();
        } else {
          if (loopId) clearTimeout(loopId);
        }
      });
    }, { threshold: 0.3 });
    
    pieEditorialObserver.observe(pieChartEditorial);

    const pieSlices = document.querySelectorAll(".pie-slice-clean");
    const sliceData = [
      { label: "Skill Coverage", score: 88, percentage: 36.1 },
      { label: "Experience Relevance", score: 74, percentage: 30.3 },
      { label: "AI Confidence", score: 82, percentage: 33.6 }
    ];

    let tooltip = null;

    const createTooltip = (label, score, percentage, event) => {
      if (tooltip) tooltip.remove();

      tooltip = document.createElement("div");
      tooltip.className = "pie-tooltip";
      tooltip.innerHTML = `
        <strong>${label}</strong>
        <div class="tooltip-score">Score: ${score}/100</div>
        <div class="tooltip-percentage">${percentage}%</div>
      `;
      document.body.appendChild(tooltip);

      const x = event.clientX + 10;
      const y = event.clientY + 10;

      tooltip.style.left = x + "px";
      tooltip.style.top = y + "px";
    };

    const removeTooltip = () => {
      if (tooltip) {
        tooltip.style.opacity = "0";
        setTimeout(() => {
          if (tooltip) tooltip.remove();
          tooltip = null;
        }, 200);
      }
    };

    pieSlices.forEach((slice, idx) => {
      slice.addEventListener("mouseenter", (e) => {
        createTooltip(sliceData[idx].label, sliceData[idx].score, sliceData[idx].percentage, e);
      });

      slice.addEventListener("mousemove", (e) => {
        if (tooltip) {
          const x = e.clientX + 10;
          const y = e.clientY + 10;
          tooltip.style.left = x + "px";
          tooltip.style.top = y + "px";
        }
      });

      slice.addEventListener("mouseleave", () => {
        removeTooltip();
      });
    });
  }

  const initPageLoadAnimations = () => {
    const scoreCard = document.querySelector(".left-panel .score-card");
    const cards = document.querySelectorAll(".right-panel .card");
    const ctaSection = document.querySelector(".cta");
    const buttons = document.querySelectorAll(".cta-btn, .download-btn, .new-analysis-btn");
    
    if (scoreCard) {
      scoreCard.style.animation = "fadeInUp 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.1s both";
    }
    
    cards.forEach((card, idx) => {
      card.style.animation = `fadeInUp 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) ${0.2 + (idx * 0.15)}s both`;
    });
    
    buttons.forEach((btn, idx) => {
      btn.style.animation = `fadeInUp 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) ${0.5 + (idx * 0.1)}s both`;
    });
    
    if (ctaSection) {
      ctaSection.style.animation = "fadeInUp 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 0.65s both";
    }
  };

  const initScrollRevealAnimations = () => {
    const revealElements = document.querySelectorAll(".reveal, .card, section");
    
    const revealObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("active");
          if (!entry.target.dataset.animationTriggered) {
            entry.target.dataset.animationTriggered = "true";
            revealObserver.unobserve(entry.target);
          }
        }
      });
    }, {
      threshold: 0.2,
      rootMargin: "0px 0px -50px 0px"
    });
    
    revealElements.forEach(el => {
      if (!el.classList.contains("page-load-animate")) {
        revealObserver.observe(el);
      }
    });
  };

  const initCardMicroInteractions = () => {
    const cards = document.querySelectorAll(".card");
    
    cards.forEach(card => {
      card.addEventListener("mouseenter", () => {
        card.style.transform = "translateY(-5px)";
        card.style.boxShadow = "0 15px 45px rgba(0, 0, 0, 0.15)";
        card.style.transition = "all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1)";
      });
      
      card.addEventListener("mouseleave", () => {
        card.style.transform = "translateY(0)";
        card.style.boxShadow = "0 5px 20px rgba(0, 0, 0, 0.08)";
      });
    });
  };

  const initButtonAnimations = () => {
    const buttons = document.querySelectorAll(".cta-btn, .download-btn, .new-analysis-btn");
    
    buttons.forEach(btn => {
      btn.addEventListener("mouseenter", () => {
        btn.style.transform = "translateY(-3px) scale(1.05)";
        btn.style.boxShadow = "0 8px 25px rgba(0, 0, 0, 0.15)";
        btn.style.transition = "all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1)";
      });
      
      btn.addEventListener("mouseleave", () => {
        btn.style.transform = "translateY(0) scale(1)";
        btn.style.boxShadow = "0 4px 12px rgba(0, 0, 0, 0.1)";
      });
      
      btn.addEventListener("click", () => {
        btn.style.transform = "scale(0.98)";
        setTimeout(() => {
          btn.style.transform = "scale(1)";
        }, 150);
      });
    });
  };

  const style = document.createElement('style');
  style.innerHTML = `
    @keyframes fadeInUp {
      from {
        opacity: 0;
        transform: translateY(30px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
  `;
  document.head.appendChild(style);

  initPageLoadAnimations();
  initScrollRevealAnimations();
  initCardMicroInteractions();
  initButtonAnimations();
});




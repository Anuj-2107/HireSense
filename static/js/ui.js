// ui.js
document.addEventListener('DOMContentLoaded', () => {
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('resume');
  const filenameDisplay = document.getElementById('filename');
  const dropText = document.getElementById('drop-text');
  const form = document.getElementById('analyze-form');
  const overlay = document.getElementById('loading-overlay');
  const themeToggle = document.getElementById('theme-toggle');

  if (dropzone && fileInput) {
    // Handle Drag & Drop
    ['dragenter', 'dragover'].forEach(eventName => {
      dropzone.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add('active');
      });
    });

    ['dragleave', 'drop'].forEach(eventName => {
      dropzone.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('active');
      });
    });

    dropzone.addEventListener('drop', (e) => {
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        // Create a new FileList using DataTransfer for better stability
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(files[0]);
        fileInput.files = dataTransfer.files;
        updateFilename(files[0].name);
      }
    });

    dropzone.addEventListener('click', (e) => {
      // If the user clicked a button or the input directly, don't trigger another click
      if (e.target.tagName === 'BUTTON' || e.target === fileInput) return;
      fileInput.click();
    });

    fileInput.addEventListener('change', () => {
      if (fileInput.files.length > 0) {
        updateFilename(fileInput.files[0].name);
      }
    });

    function updateFilename(name) {
      filenameDisplay.innerText = name;
      filenameDisplay.style.color = '#10b981';
      filenameDisplay.style.fontWeight = 'bold';
      dropText.innerHTML = '<i class="fas fa-check-circle"></i> File selected!';
      dropText.style.color = '#10b981';
    }
  }

  // Handle Form Submit
  if (form) {
    form.addEventListener('submit', (e) => {
      if (!fileInput.files || fileInput.files.length === 0) {
        e.preventDefault();
        alert('Please select a resume file first.');
        return;
      }

      // Visual feedback
      overlay.classList.add('active');

      // For certain browsers, starting the upload immediately after a secondary 
      // click/drag event causes ERR_UPLOAD_FILE_CHANGED. A tiny delay can help.
      // However, form.submit() is safer than letting the event proceed if we want to be sure.
    });
  }

  // Theme Toggle
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      document.body.classList.toggle('dark-theme');
      const isDark = document.body.classList.contains('dark-theme');
      themeToggle.querySelector('i').className = isDark ? 'fas fa-sun' : 'fas fa-moon';
      themeToggle.querySelector('span').innerText = isDark ? 'Light' : 'Dark';
      localStorage.setItem('theme', isDark ? 'dark' : 'light');
    });
    
    // Load saved theme preference
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
      document.body.classList.add('dark-theme');
      themeToggle.querySelector('i').className = 'fas fa-sun';
      themeToggle.querySelector('span').innerText = 'Light';
    }
  }
});
/* Flask MVC App - Main JavaScript */

// Alpine.js global store
document.addEventListener("alpine:init", () => {
  Alpine.store("app", {
    loading: false,
    notifications: [],

    setLoading(state) {
      this.loading = state;
    },

    addNotification(message, type = "info") {
      const id = Date.now();
      this.notifications.push({
        id,
        message,
        type,
        show: true,
      });

      // Auto-remove after 5 seconds
      setTimeout(() => {
        this.removeNotification(id);
      }, 5000);
    },

    removeNotification(id) {
      const index = this.notifications.findIndex((n) => n.id === id);
      if (index > -1) {
        this.notifications[index].show = false;
        setTimeout(() => {
          this.notifications.splice(index, 1);
        }, 300);
      }
    },
  });
});

// Utility functions
const Utils = {
  // Debounce function
  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },

  // Format date
  formatDate(date, locale = "en-US") {
    return new Intl.DateTimeFormat(locale, {
      year: "numeric",
      month: "long",
      day: "numeric",
    }).format(new Date(date));
  },

  // Validate email
  isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  },

  // Copy to clipboard
  async copyToClipboard(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (err) {
      console.error("Failed to copy: ", err);
      return false;
    }
  },

  // Show notification
  showNotification(message, type = "info") {
    Alpine.store("app").addNotification(message, type);
  },

  // AJAX helper
  async request(url, options = {}) {
    const defaultOptions = {
      headers: {
        "Content-Type": "application/json",
      },
    };

    const config = { ...defaultOptions, ...options };

    try {
      const response = await fetch(url, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || "Request failed");
      }

      return data;
    } catch (error) {
      console.error("Request error:", error);
      throw error;
    }
  },
};

// Make Utils globally available
window.Utils = Utils;

// Form validation helpers
const FormValidation = {
  rules: {
    required: (value) => {
      return (
        value !== null && value !== undefined && value.toString().trim() !== ""
      );
    },

    email: (value) => {
      return Utils.isValidEmail(value);
    },

    minLength: (value, length) => {
      return value && value.length >= length;
    },

    maxLength: (value, length) => {
      return !value || value.length <= length;
    },

    match: (value, compareValue) => {
      return value === compareValue;
    },
  },

  validate(value, rules) {
    for (const rule of rules) {
      if (!this.rules[rule.type](value, rule.param)) {
        return { valid: false, message: rule.message };
      }
    }
    return { valid: true };
  },
};

window.FormValidation = FormValidation;

// Component: Navigation
function navigationComponent() {
  return {
    mobileMenuOpen: false,
    userMenuOpen: false,

    toggleMobileMenu() {
      this.mobileMenuOpen = !this.mobileMenuOpen;
    },

    toggleUserMenu() {
      this.userMenuOpen = !this.userMenuOpen;
    },

    closeMobileMenu() {
      this.mobileMenuOpen = false;
    },

    closeUserMenu() {
      this.userMenuOpen = false;
    },
  };
}

// Component: Flash Messages
function flashMessages() {
  return {
    messages: [],

    init() {
      // Auto-hide flash messages after 5 seconds
      this.$nextTick(() => {
        this.messages = Array.from(this.$el.querySelectorAll(".alert")).map(
          (el, index) => ({
            id: index,
            element: el,
            show: true,
          })
        );

        this.messages.forEach((message) => {
          setTimeout(() => {
            this.hideMessage(message.id);
          }, 5000);
        });
      });
    },

    hideMessage(id) {
      const message = this.messages.find((m) => m.id === id);
      if (message) {
        message.show = false;
        setTimeout(() => {
          if (message.element && message.element.parentNode) {
            message.element.parentNode.removeChild(message.element);
          }
        }, 300);
      }
    },
  };
}

// Component: Search
function searchComponent() {
  return {
    query: "",
    results: [],
    loading: false,
    showResults: false,

    search: Utils.debounce(async function () {
      if (this.query.length < 2) {
        this.results = [];
        this.showResults = false;
        return;
      }

      this.loading = true;

      try {
        // Replace with your search endpoint
        const data = await Utils.request(
          `/api/search?q=${encodeURIComponent(this.query)}`
        );
        this.results = data.results || [];
        this.showResults = true;
      } catch (error) {
        console.error("Search error:", error);
        this.results = [];
      } finally {
        this.loading = false;
      }
    }, 300),

    clearSearch() {
      this.query = "";
      this.results = [];
      this.showResults = false;
    },

    selectResult(result) {
      // Handle result selection
      window.location.href = result.url;
    },
  };
}

// Component: Modal
function modalComponent() {
  return {
    show: false,
    title: "",
    content: "",

    open(title = "", content = "") {
      this.title = title;
      this.content = content;
      this.show = true;
      document.body.style.overflow = "hidden";
    },

    close() {
      this.show = false;
      document.body.style.overflow = "auto";
    },

    init() {
      // Close modal on escape key
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && this.show) {
          this.close();
        }
      });
    },
  };
}

// Component: Data Table
function dataTableComponent() {
  return {
    data: [],
    filteredData: [],
    currentPage: 1,
    itemsPerPage: 10,
    sortField: "",
    sortDirection: "asc",
    searchQuery: "",

    init() {
      this.filteredData = this.data;
    },

    get paginatedData() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      const end = start + this.itemsPerPage;
      return this.filteredData.slice(start, end);
    },

    get totalPages() {
      return Math.ceil(this.filteredData.length / this.itemsPerPage);
    },

    sort(field) {
      if (this.sortField === field) {
        this.sortDirection = this.sortDirection === "asc" ? "desc" : "asc";
      } else {
        this.sortField = field;
        this.sortDirection = "asc";
      }

      this.filteredData.sort((a, b) => {
        const aVal = a[field];
        const bVal = b[field];

        if (this.sortDirection === "asc") {
          return aVal > bVal ? 1 : -1;
        } else {
          return aVal < bVal ? 1 : -1;
        }
      });
    },

    filter() {
      if (!this.searchQuery) {
        this.filteredData = this.data;
      } else {
        this.filteredData = this.data.filter((item) =>
          Object.values(item).some((value) =>
            value
              .toString()
              .toLowerCase()
              .includes(this.searchQuery.toLowerCase())
          )
        );
      }
      this.currentPage = 1;
    },

    nextPage() {
      if (this.currentPage < this.totalPages) {
        this.currentPage++;
      }
    },

    prevPage() {
      if (this.currentPage > 1) {
        this.currentPage--;
      }
    },

    goToPage(page) {
      if (page >= 1 && page <= this.totalPages) {
        this.currentPage = page;
      }
    },
  };
}

// Make components globally available
window.navigationComponent = navigationComponent;
window.flashMessages = flashMessages;
window.searchComponent = searchComponent;
window.modalComponent = modalComponent;
window.dataTableComponent = dataTableComponent;

// Initialize app
document.addEventListener("DOMContentLoaded", function () {
  console.log("Flask MVC App initialized");

  // Add any global initialization here

  // Show loading indicator for form submissions
  document.addEventListener("submit", function (e) {
    const form = e.target;
    const submitButton = form.querySelector('button[type="submit"]');

    if (submitButton) {
      submitButton.disabled = true;
      // Add loading state if using Alpine.js
      if (submitButton._x_dataStack) {
        Alpine.store("app").setLoading(true);
      }
    }
  });

  // Auto-focus first input field in forms
  const firstInput = document.querySelector(
    'form input:not([type="hidden"]):first-of-type'
  );
  if (firstInput) {
    firstInput.focus();
  }
});

// Service Worker registration (optional)
if ("serviceWorker" in navigator) {
  window.addEventListener("load", function () {
    navigator.serviceWorker
      .register("/static/js/sw.js")
      .then(function (registration) {
        console.log("ServiceWorker registration successful");
      })
      .catch(function (err) {
        console.log("ServiceWorker registration failed");
      });
  });
}

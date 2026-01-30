const addToCartForm = document.getElementById('add-to-cart-form');
if (addToCartForm) {
    addToCartForm.addEventListener('submit', function (event) {
        event.preventDefault();
        let formData = new FormData(this);
        fetch(this.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
            .then(response => {
                if (!response.ok) {
                    return response.text().then(text => {
                        throw new Error(`Network response was not ok: ${response.status} - ${text}`);
                    });
                }
                return response.json();
            })
            .then(data => {
                // Create alert HTML from message
                const alertClass = data.success ? 'alert-success' : 'alert-error';
                const alertHtml = `
                <div class="alert-container">
                    <div class="alert ${alertClass}">
                        ${data.message}
                    </div>
                </div>
            `;
                const alertPlaceholder = document.getElementById('alert-placeholder');
                if (alertPlaceholder) {
                    alertPlaceholder.innerHTML = alertHtml;
                    // Auto-close after 5 seconds
                    setTimeout(() => {
                        alertPlaceholder.innerHTML = '';
                    }, 5000);
                }
                console.log('Response data:', data);
            })
            .catch(error => {
                console.error('Fetch error:', error);
            });
    });
}
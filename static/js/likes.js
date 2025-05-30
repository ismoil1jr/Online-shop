document.addEventListener('DOMContentLoaded', function() {
    console.log('Like functionality initialized');
    
    // Find all like buttons
    const likeButtons = document.querySelectorAll('.like-btn');
    console.log('Found like buttons:', likeButtons.length);
    
    // Add click event listener to each button
    likeButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            console.log('Like button clicked');
            
            const productId = this.getAttribute('data-product-id');
            console.log('Product ID:', productId);
            
            // Get CSRF token
            const csrftoken = getCookie('csrftoken');
            console.log('CSRF Token:', csrftoken ? 'Found' : 'Not found');
            
            // Send AJAX request
            fetch(`/like/${productId}/`, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': csrftoken
                }
            })
            .then(response => {
                console.log('Response status:', response.status);
                return response.json();
            })
            .then(data => {
                console.log('Response data:', data);
                
                // Update like button state
                if (data.liked) {
                    this.classList.add('active');
                    this.querySelector('.like-icon').textContent = '❤️';
                } else {
                    this.classList.remove('active');
                    this.querySelector('.like-icon').textContent = '🤍';
                }
                
                // Update like count
                this.querySelector('.like-count').textContent = data.count;
            })
            .catch(error => {
                console.error('Error:', error);
            });
        });
    });
    
    // Function to get CSRF token from cookies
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
});
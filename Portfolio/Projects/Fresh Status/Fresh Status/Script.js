function updateCountdown() {
    const expDate = '{{ expiration_date }}' !== 'Unknown' ? new Date('{{ expiration_date }}') : null;
    if (expDate && !isNaN(expDate.getTime())) {
        const now = new Date();
        const diff = expDate - now;
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));
        const countdownEl = document.getElementById('countdown');

        if (days <= 0) {
            countdownEl.textContent = `Expired ${Math.abs(days)} days ago`;
            countdownEl.style.color = '#ff4444';
        } else {
            countdownEl.textContent = `${days} days`;
        }
    }
}

// Update countdown every minute
setInterval(updateCountdown, 60000);
updateCountdown();

// Calculate and display timeline dates
function updateTimeline() {
    const timeline = document.querySelector('.timeline');
    const optimal = document.querySelector('.timeline-optimal');
    const suboptimal = document.querySelector('.timeline-suboptimal');

    // Remove existing point if any
    const existingPoint = document.querySelector('.timeline-point');
    if (existingPoint) existingPoint.remove();

    const today = new Date();
    const startDate = today.toISOString().split('T')[0];
    const expDate = '{{ expiration_date }}' !== 'Unknown' ? new Date('{{ expiration_date }}') : null;

    document.querySelector('.start-date').textContent = today.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

    if (!expDate || isNaN(expDate.getTime())) {
        document.querySelector('.expiration-date').textContent = '???';
        document.querySelector('.end-date').textContent = '???';
        optimal.style.width = '0';
        suboptimal.style.width = '0';
    } else {
        const optimalDays = Math.floor((expDate - today) / (1000 * 60 * 60 * 24));
        const suboptimalDays = Math.floor(optimalDays * 0.3);
        const endDate = new Date(expDate.getTime() + (suboptimalDays * 24 * 60 * 60 * 1000));

        document.querySelector('.expiration-date').textContent = expDate.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        document.querySelector('.end-date').textContent = endDate.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

        const totalDays = Math.floor((endDate - today) / (1000 * 60 * 60 * 24)) * 1.2; // Extended by 20%
        const optimalWidth = (optimalDays / totalDays * 100);
        const suboptimalWidth = (suboptimalDays / totalDays * 100);

        // Create point for optimal end
        const point = document.createElement('div');
        point.className = 'timeline-point';
        point.style.left = optimalWidth + '%';
        const label = document.createElement('div');
        label.className = 'timeline-label';

        const daysUntilExpiration = Math.floor((expDate - today) / (1000 * 60 * 60 * 24));
        if (daysUntilExpiration <= 0) {
            point.style.backgroundColor = '#ff4444';
            label.style.color = '#ff4444';
            label.textContent = `Expired ${Math.abs(daysUntilExpiration)} days ago`;
        } else {
            label.textContent = 'Best by';
        }

        label.style.left = optimalWidth + '%';
        timeline.appendChild(point);
        timeline.appendChild(label);

        // Animate the lines
        setTimeout(() => {
            optimal.style.width = optimalWidth + '%';
            setTimeout(() => {
                suboptimal.style.left = optimalWidth + '%';
                suboptimal.style.width = suboptimalWidth + '%';
            }, 1000);
        }, 500);
    }
}

// Call on page load
window.addEventListener('load', updateTimeline);

function openEditModal() {
    document.getElementById('editModal').style.display = 'block';
}

function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
}

// Close modal when clicking outside
window.onclick = function(event) {
    if (event.target == document.getElementById('editModal')) {
        closeEditModal();
    }
};

// Timeline hover functionality
const timeline = document.getElementById('timeline');
const hoverDate = document.querySelector('.hover-date');

// Create cursor dot
const cursorDot = document.createElement('div');
cursorDot.className = 'cursor-dot';
timeline.appendChild(cursorDot);

timeline.addEventListener('mousemove', function(e) {
    const rect = timeline.getBoundingClientRect();
    const percentage = (e.clientX - rect.left) / rect.width;

    // Update cursor dot position
    cursorDot.style.left = (e.clientX - rect.left) + 'px';
    cursorDot.style.top = '50%';

    const today = new Date();
    const expDate = '{{ expiration_date }}' !== 'Unknown' ? new Date('{{ expiration_date }}') : null;

    if (expDate && !isNaN(expDate.getTime())) {
        const totalDays = Math.floor((expDate - today) / (1000 * 60 * 60 * 24)) * 1.3;
        const daysFromStart = Math.floor(totalDays * percentage);
        const hoverDateValue = new Date(today.getTime() + (daysFromStart * 24 * 60 * 60 * 1000));

        hoverDate.textContent = hoverDateValue.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        hoverDate.style.left = `${percentage * 100}%`;
        hoverDate.style.display = 'block';
    }
});

timeline.addEventListener('mouseleave', function() {
    hoverDate.style.display = 'none';
    cursorDot.style.display = 'none';
});

timeline.addEventListener('mouseenter', function() {
    cursorDot.style.display = 'block';
});

// Touch support
timeline.addEventListener('touchmove', function(e) {
    e.preventDefault();
    const rect = timeline.getBoundingClientRect();
    const touch = e.touches[0];
    const percentage = (touch.clientX - rect.left) / rect.width;

    cursorDot.style.left = touch.clientX - rect.left + 'px';
    cursorDot.style.top = touch.clientY - rect.top + 'px';
    cursorDot.style.display = 'block';

    // Update hover date for touch
    const today = new Date();
    const expDate = '{{ expiration_date }}' !== 'Unknown' ? new Date('{{ expiration_date }}') : null;
    if (expDate && !isNaN(expDate.getTime())) {
        const totalDays = Math.floor((expDate - today) / (1000 * 60 * 60 * 24)) * 1.3;
        const daysFromStart = Math.floor(totalDays * percentage);
        const hoverDateValue = new Date(today.getTime() + (daysFromStart * 24 * 60 * 60 * 1000));

        hoverDate.textContent = hoverDateValue.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
        hoverDate.style.left = `${percentage * 100}%`;
        hoverDate.style.display = 'block';
    }
});

timeline.addEventListener('touchend', function() {
    hoverDate.style.display = 'none';
    cursorDot.style.display = 'none';
});

// Image modal functionality
function openImageModal() {
    document.getElementById('imageModal').style.display = 'block';
}

function closeImageModal() {
    document.getElementById('imageModal').style.display = 'none';
}

function updateImage() {
    const imageUrl = document.getElementById('new_image_url').value;
    const imageFile = document.getElementById('image_upload').files[0];

    if (imageFile) {
        const formData = new FormData();
        formData.append('image', imageFile);

        fetch(`/upload_image/{{ upc_code }}`, {
            method: 'POST',
            body: formData
        })
        .then(() => window.location.reload());
    } else if (imageUrl) {
        fetch(`/update_image/{{ upc_code }}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ image_url: imageUrl })
        })
        .then(() => window.location.reload());
    }
}

// Focus on the input field when the page loads
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('barcode')?.focus();
});

// Handle keyboard input anywhere on the page
document.addEventListener('keypress', function(e) {
    if (!document.activeElement.matches('input, textarea')) {
        const barcodeInput = document.getElementById('barcode');
        if (barcodeInput) {
            barcodeInput.focus();
            barcodeInput.value += e.key;
        }
    }
});

// Product deletion functions
function deleteProductAndImage(upcCode) {
    fetch(`/delete/${upcCode}`, { method: 'GET' })
        .then(() => {
            fetch(`/delete_image/${upcCode}`, { method: 'GET' })
                .then(() => window.location.reload());
        });
}

function deleteAllProducts() {
    if (confirm('Are you sure you want to delete all products?')) {
        fetch('/delete_all', { method: 'GET' })
            .then(() => window.location.reload());
    }
}

// Settings modal functions
function openSettingsModal() {
    document.getElementById('settingsModal').style.display = 'block';
    fetch('/get_settings')
        .then(response => response.json())
        .then(data => {
            document.getElementById('autoDeleteExpired').checked = data.auto_delete_expired;
        })
        .catch(error => console.error('Error loading settings:', error));
}

function closeSettingsModal() {
    document.getElementById('settingsModal').style.display = 'none';
}

function saveSettings() {
    const autoDeleteExpired = document.getElementById('autoDeleteExpired').checked;
    fetch('/save_settings', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            auto_delete_expired: autoDeleteExpired
        })
    })
    .then(response => response.json())
    .then(data => {
        alert('Settings saved successfully!');
        closeSettingsModal();
    })
    .catch(error => {
        console.error('Error saving settings:', error);
        alert('Failed to save settings. Please try again.');
    });
}

// Close modal when clicking outside
window.onclick = function(event) {
    const settingsModal = document.getElementById('settingsModal');
    const editModal = document.getElementById('editModal');
    const imageModal = document.getElementById('imageModal');

    if (event.target == settingsModal) {
        closeSettingsModal();
    }
    if (event.target == editModal) {
        closeEditModal();
    }
    if (event.target == imageModal) {
        closeImageModal();
    }
};

function changeSorting() {
    const sort = document.getElementById('sortSelect').value;
    window.location.href = `/?sort=${sort}`;
}

// Edit modal functions

function resetForm() {
    const productNameField = document.getElementById('product_name');
    const descriptionField = document.getElementById('description');
    const newDateField = document.getElementById('new_date');
    const storageOptionField = document.getElementById('storage_option');
    const categoryField = document.getElementById('category');

    if (productNameField) productNameField.value = originalProductName;
    if (descriptionField) descriptionField.value = originalDescription;
    if (newDateField) newDateField.value = "";
    if (storageOptionField) storageOptionField.value = originalStorageOption || '';
    if (categoryField) categoryField.value = originalCategory || 'Other';
}
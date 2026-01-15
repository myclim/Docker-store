function applyFilters() {
    const status = document.getElementById('statusFilter').value;
    const date = document.getElementById('dateFilter').value;
    const url = new URL(window.location.href);

    if (status) {
        url.searchParams.set('status', status);
    } else {
        url.searchParams.delete('status');
    }

    if (date) {
        url.searchParams.set('days', date);
    } else {
        url.searchParams.delete('days');
    }

    window.location.href = url.toString();
}

function resetFilters() {
    window.location.href = window.location.pathname;
}

document.querySelectorAll('.table tbody tr').forEach(row => {
    row.addEventListener('mouseenter', function () {
        this.style.transform = 'translateY(-2px)';
        this.style.transition = 'transform 0.2s ease';
        this.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
    });

    row.addEventListener('mouseleave', function () {
        this.style.transform = 'translateY(0)';
        this.style.boxShadow = 'none';
    });
});
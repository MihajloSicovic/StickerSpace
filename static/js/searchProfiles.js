/*
    ========================================
        Autor:      Dušica Tasić
        Kreirano:   14.04.2026.

        Izmene:     Marta Runtić
        Datum:      09.07.2026.
        Opis:       Pretraga korisnika po substingu korisničkog imena
                    putem AJAX poziva ka Django backendu.
                    Rezultati se prikazuju na klik dugmeta Search.
    ========================================
*/

const resultsDiv = document.getElementById('results');
const emptyDiv   = document.getElementById('empty');
const searchBtn  = document.getElementById('searchBtn');
const searchInput = document.querySelector('input[type="text"]');

// Pretraga na klik dugmeta
searchBtn.addEventListener('click', () => {
    searchUsers();
});

// Pretraga na Enter
searchInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') searchUsers();
});

function searchUsers() {
    const query = searchInput.value.trim();

    resultsDiv.innerHTML = '';
    emptyDiv.style.display = 'none';

    if (query === '') return;

    const csrfToken = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];

    fetch(`/api/search-profiles/?q=${encodeURIComponent(query)}`, {
        method: 'GET',
        headers: { 'X-CSRFToken': csrfToken || '' },
    })
    .then(r => r.json())
    .then(data => {
        if (!data.users || data.users.length === 0) {
            emptyDiv.style.display = 'block';
            return;
        }

        data.users.forEach(user => {
            const div = document.createElement('div');
            div.className = 'userRow';
            div.textContent = user.username;

            div.addEventListener('click', () => {
                window.location.href = `/profile/?user=${encodeURIComponent(user.username)}`;
            });

            resultsDiv.appendChild(div);
        });
    })
    .catch(() => {
        emptyDiv.textContent = 'Error loading users.';
        emptyDiv.style.display = 'block';
    });
}

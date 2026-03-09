const menuToggle = document.getElementById('menuToggle');
const mainNav = document.getElementById('mainNav');
const searchBtn = document.getElementById('searchBtn');

function isMobileMenu() {
    return window.matchMedia('(max-width: 760px)').matches;
}

if (menuToggle && mainNav) {
    menuToggle.addEventListener('click', () => {
        if (isMobileMenu()) {
            mainNav.classList.toggle('open');
            return;
        }
        mainNav.classList.toggle('collapsed');
    });
}

const courseSearch = document.getElementById('courseSearch');
const courseTable = document.getElementById('courseTable');

if (courseSearch && courseTable) {
    courseSearch.addEventListener('input', () => {
        const query = courseSearch.value.toLowerCase();
        const rows = courseTable.querySelectorAll('tbody tr');
        rows.forEach((row) => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(query) ? '' : 'none';
        });
    });
}

if (searchBtn) {
    searchBtn.addEventListener('click', () => {
        const searchField = document.getElementById('courseSearch');

        if (searchField) {
            searchField.scrollIntoView({ behavior: 'smooth', block: 'center' });
            searchField.focus();
            return;
        }

        window.location.href = '/academics#courses';
    });
}

const semesterSelect = document.getElementById('semesterSelect');
const daySelect = document.getElementById('daySelect');
const loadTimetable = document.getElementById('loadTimetable');
const timetableResult = document.getElementById('timetableResult');

async function fetchTimetable() {
    if (!semesterSelect || !daySelect || !timetableResult) return;

    const semester = semesterSelect.value;
    const day = daySelect.value;
    timetableResult.textContent = 'Loading...';

    try {
        const res = await fetch(`/api/timetable?semester=${encodeURIComponent(semester)}&day=${encodeURIComponent(day)}`);
        const data = await res.json();
        if (!data.classes || data.classes.length === 0) {
            timetableResult.textContent = `No classes scheduled for ${day}, Semester ${semester}.`;
            return;
        }

        const html = [`<h3>Semester ${data.semester} - ${data.day}</h3>`, '<ul>'];
        data.classes.forEach((item) => html.push(`<li>${item}</li>`));
        html.push('</ul>');
        timetableResult.innerHTML = html.join('');
    } catch (error) {
        timetableResult.textContent = 'Unable to load timetable right now.';
    }
}

if (loadTimetable) {
    loadTimetable.addEventListener('click', fetchTimetable);
    fetchTimetable();
}

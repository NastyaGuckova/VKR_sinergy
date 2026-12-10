function handleNoteClick(noteId) {
    window.location.href = `/note_detail/${noteId}`;
}

function handleDeleteClick(noteId) {
    // Логика удаления заметки
    console.log(`Удалить заметку с ID: ${noteId}`);
}

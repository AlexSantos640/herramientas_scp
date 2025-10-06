
function addRow(){
  const table = document.getElementById('itemsTable').getElementsByTagName('tbody')[0];
  const newRow = table.rows[0].cloneNode(true);
  const selects = newRow.querySelectorAll('select');
  selects.forEach(s=> s.selectedIndex = 0);
  const inputs = newRow.querySelectorAll('input');
  inputs.forEach(i=> i.value = '');
  table.appendChild(newRow);
}
function removeRow(btn){
  const tr = btn.closest('tr');
  const table = tr.parentNode;
  if(table.rows.length > 1){
    tr.remove();
  } else {
    alert('Debe dejar al menos una fila.');
  }
}

// Hương Tết. Quatet trên máy và biểu mẫu GitHub Pages.
const TARGET = '1ZUn9oTTzrkc42xMBY0tRikFTYQRO9WbnVF53EPHJbCQ';
const KEY = '__SERVER_KEY__';
const COLUMNS = ['Thời gian (VN)','Loại yêu cầu','Họ và tên','Số điện thoại','Email','Sản phẩm quan tâm','Kích thước','Công ty','Số lượng và ngân sách','Nhu cầu','Lời nhắn','Trang gửi','Mã yêu cầu'];
function reply(ok,id) {
  return ContentService.createTextOutput(JSON.stringify({ok,id})).setMimeType(ContentService.MimeType.JSON);
}
function doPost(event) {
  try {
    if (event.postData.contents.length>26000) return reply(false);
    const input=JSON.parse(event.postData.contents);
    if (input.source==='qua-tet-pages' && input.kind==='status') return reply(true,'pages-v1');
    let row;
    if (input.source==='qua-tet-pages') {
      row=formRequest(input);
    } else {
      const {payload,signature}=input;
      if (KEY.length < 40 || typeof payload !== 'string' || payload.length > 12000) return reply(false);
      const expected = Utilities.computeHmacSha256Signature(payload,KEY,Utilities.Charset.UTF_8)
        .map(b => ('0'+(b&255).toString(16)).slice(-2)).join('');
      if (signature !== expected) return reply(false);
      const signed=JSON.parse(payload);
      if (signed.sheet!==TARGET) return reply(false);
      row=signed.row;
    }
    const tab = SpreadsheetApp.openById(TARGET).getSheets().find(t=>t.getSheetId()===0);
    if (!tab || tab.getRange(1,1,1,COLUMNS.length).getDisplayValues()[0].some((v,i)=>v!==COLUMNS[i])) return reply(false);
    if (row === null) return reply(true,TARGET);
    if (!Array.isArray(row) || row.length !== COLUMNS.length || !row.every(x=>typeof x==='string') || !/^[a-f0-9]{32}$/.test(row[12])) return reply(false);
    const lock = LockService.getScriptLock();
    lock.waitLock(15000);
    try {
      const last = tab.getLastRow();
      const exists = last>1 && tab.getRange(2,13,last-1,1).createTextFinder(row[12]).matchEntireCell(true).findNext();
      if (!exists) {
        if (last>=tab.getMaxRows()) tab.insertRowsAfter(last,100);
        const target = tab.getRange(last+1,1,1,COLUMNS.length);
        const text = row.map(v=>/^[=+@'-]/.test(v) ? "'"+v : v);
        target.setNumberFormat('@').setValues([text]).setWrap(true);
        SpreadsheetApp.flush();
        if (tab.getRange(last+1,13).getDisplayValue()!==row[12]) return reply(false);
      }
      return reply(true,row[12]);
    } finally {lock.releaseLock();}
  } catch (_) {return reply(false);}
}

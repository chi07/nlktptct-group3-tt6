const fs = require('node:fs');
const ts = require('typescript');

const files = JSON.parse(fs.readFileSync(0, 'utf8'));
const items = [];
const unsupported = [];
let statements = 0;
let described = 0;

for (const {path, content} of files) {
  const tree = ts.createSourceFile(path, content, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
  if (tree.parseDiagnostics.length) {
    const diagnostic = tree.parseDiagnostics[0];
    const line = tree.getLineAndCharacterOfPosition(diagnostic.start ?? 0).line + 1;
    process.stdout.write(JSON.stringify({error: `${path}:${line}: ${ts.flattenDiagnosticMessageText(diagnostic.messageText, ' ')}`}));
    process.exit(0);
  }
  const lineAt = position => tree.getLineAndCharacterOfPosition(position).line + 1;
  const code = node => node.getText(tree).slice(0, 300);

  function visit(node, parent = null) {
    const line = lineAt(node.getStart(tree));
    let kind;
    let text;
    if (ts.isFunctionDeclaration(node) || ts.isMethodDeclaration(node) ||
        ts.isArrowFunction(node) || ts.isFunctionExpression(node)) {
      kind = 'function';
      text = `Khai báo hàm ${node.name?.getText(tree) || '(ẩn danh)'} với tham số ${node.parameters.map(code).join(', ') || '(không có)'}.`;
      if (!node.body) text += ' Chỉ có chữ ký.';
      else if (!ts.isBlock(node.body)) text += ` Trả về \`${code(node.body)}\`.`;
    } else if (ts.isClassDeclaration(node)) {
      kind = 'class';
      text = `Khai báo lớp ${node.name?.getText(tree) || '(ẩn danh)'}.`;
    } else if (ts.isIfStatement(node)) {
      kind = 'condition';
      text = `Kiểm tra \`${code(node.expression)}\` để chọn nhánh if${node.elseStatement ? ' hoặc else' : ''}.`;
    } else if (ts.isReturnStatement(node)) {
      kind = 'return';
      text = node.expression ? `Trả về \`${code(node.expression)}\`.` : 'Trả về không có biểu thức.';
    } else if (ts.isThrowStatement(node) || ts.isVariableStatement(node) || ts.isImportDeclaration(node)) {
      kind = ts.isThrowStatement(node) ? 'raise' : ts.isImportDeclaration(node) ? 'import' : 'assignment';
      text = code(node);
    } else if (ts.isCallExpression(node) || ts.isAwaitExpression(node)) {
      kind = ts.isCallExpression(node) ? 'call' : 'await';
      text = code(node);
    } else if (ts.isIterationStatement(node, false)) {
      kind = 'loop';
      text = `Vòng lặp ${ts.SyntaxKind[node.kind]} với phần đầu \`${content.slice(node.getStart(tree), node.statement.getStart(tree)).trim().slice(0, 300)}\`.`;
    }
    if (ts.isStatement(node) && !ts.isBlock(node)) {
      statements++;
      if (kind) described++;
      else if (ts.isExpressionStatement(node) && (ts.isCallExpression(node.expression) || ts.isAwaitExpression(node.expression))) described++;
      else unsupported.push({path, line, node: ts.SyntaxKind[node.kind]});
    }
    if (kind) {
      const id = `${path}:${line}:${items.length + 1}`;
      items.push({id, path, line, end_line: lineAt(Math.max(node.getStart(tree), node.end - 1)),
        kind, text, parent_id: parent, language: 'typescript', source: 'ast_rule',
        validation: {status: 'pending', note: ''}});
      parent = id;
    }
    ts.forEachChild(node, child => { visit(child, parent); });
  }
  visit(tree);
}
process.stdout.write(JSON.stringify({items, statements, described, unsupported}));

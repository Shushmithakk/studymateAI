import React from 'react';

/**
 * Lightweight formatting component for academic text.
 * Renders bold, code blocks, lists, and headings cleanly without heavy external dependencies.
 */
export default function MarkdownText({ content }) {
  if (!content) return null;

  // Split into lines
  const lines = content.split('\n');
  const elements = [];
  let inCodeBlock = false;
  let codeBuffer = [];
  let codeLanguage = '';

  lines.forEach((line, index) => {
    // Check for code block fence
    if (line.trim().startsWith('```')) {
      if (!inCodeBlock) {
        inCodeBlock = true;
        codeLanguage = line.trim().replace('```', '');
        codeBuffer = [];
      } else {
        inCodeBlock = false;
        elements.push(
          <pre key={`code-${index}`}>
            <code>{codeBuffer.join('\n')}</code>
          </pre>
        );
      }
      return;
    }

    if (inCodeBlock) {
      codeBuffer.push(line);
      return;
    }

    // Headings
    if (line.startsWith('### ')) {
      elements.push(<h3 key={`h3-${index}`} style={{ margin: '0.8rem 0 0.4rem', color: '#1e293b' }}>{formatInline(line.substring(4))}</h3>);
      return;
    }
    if (line.startsWith('#### ')) {
      elements.push(<h4 key={`h4-${index}`} style={{ margin: '0.6rem 0 0.3rem', color: '#334155' }}>{formatInline(line.substring(5))}</h4>);
      return;
    }

    // Bullet lists
    if (line.trim().startsWith('- ') || line.trim().startsWith('* ')) {
      elements.push(
        <li key={`li-${index}`} style={{ marginLeft: '1.25rem', marginBottom: '0.25rem' }}>
          {formatInline(line.trim().substring(2))}
        </li>
      );
      return;
    }

    // Numbered lists
    const numMatch = line.trim().match(/^(\d+)\.\s+(.*)/);
    if (numMatch) {
      elements.push(
        <div key={`num-${index}`} style={{ marginLeft: '0.5rem', marginBottom: '0.3rem', display: 'flex', gap: '0.4rem' }}>
          <strong>{numMatch[1]}.</strong>
          <span>{formatInline(numMatch[2])}</span>
        </div>
      );
      return;
    }

    // Empty lines
    if (!line.trim()) {
      elements.push(<div key={`empty-${index}`} style={{ height: '0.5rem' }} />);
      return;
    }

    // Standard paragraph
    elements.push(
      <p key={`p-${index}`} style={{ marginBottom: '0.4rem' }}>
        {formatInline(line)}
      </p>
    );
  });

  return <div className="formatted-text">{elements}</div>;
}

function formatInline(text) {
  // Simple regex for bold **text** and inline `code`
  const parts = [];
  let remaining = text;
  let keyIdx = 0;

  // Split by inline code first
  const codeParts = remaining.split(/(`[^`]+`)/);
  return codeParts.map((part, pIdx) => {
    if (part.startsWith('`') && part.endsWith('`')) {
      return <code key={`c-${pIdx}`}>{part.slice(1, -1)}</code>;
    }

    // Handle **bold**
    const boldParts = part.split(/(\*\*[^*]+\*\*)/);
    return boldParts.map((bPart, bIdx) => {
      if (bPart.startsWith('**') && bPart.endsWith('**')) {
        return <strong key={`b-${pIdx}-${bIdx}`}>{bPart.slice(2, -2)}</strong>;
      }
      return bPart;
    });
  });
}

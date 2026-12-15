import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it } from 'vitest';
import { App } from './App';

describe('App', () => {
  it('renders the proof heading', () => {
    const html = renderToStaticMarkup(<App />);
    expect(html).toContain('Proof Frontend');
    expect(html).toContain('React 19.3.1');
  });
});

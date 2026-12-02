const INDENT_PER_LEVEL_PX = 20;

export function indentationStyle(level) {
  return level > 0 ? { marginLeft: `${level * INDENT_PER_LEVEL_PX}px` } : undefined;
}

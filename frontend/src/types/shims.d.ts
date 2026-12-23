// Minimal shims to prevent red squiggles when node_modules aren't installed locally.
// These are NOT used in production builds (Docker will install real deps).

// React and JSX runtime shims
declare module "react" {
  export type FC<P = any> = (props: P & { children?: any }) => any;
  export function useState<T = any>(
    initial: T
  ): [T, (value: T | ((prev: T) => T)) => void];
  export function useEffect(effect: any, deps?: any[]): void;
  export function useRef<T = any>(initial: T): { current: T };
  export const useMemo: any;
  export const useCallback: any;
  const _default: any;
  export default _default;
}

declare module "react/jsx-runtime" {
  export const jsx: any;
  export const jsxs: any;
  export const Fragment: any;
}

// Common UI deps shims
declare module "lucide-react" {
  export const HeartPulse: any;
  export const Activity: any;
  export const Stethoscope: any;
  export const Sparkles: any;
  export const Star: any;
  export const Shield: any;
  export const Upload: any;
  export const Loader: any;
  export const Mic: any;
  export const Square: any;
  export const Trash2: any;
  export const Download: any;
  export const BarChart2: any;
  export const ListChecks: any;
  export const TrendingUp: any;
  export const Moon: any;
  export const Sun: any;
  export const BarChart3: any;
  export const List: any;
  export const MessageCircle: any;
  export const Heart: any;
  export const User: any;
  const whatever: any;
  export default whatever;
}

declare module "recharts" {
  export const ResponsiveContainer: any;
  export const BarChart: any;
  export const Bar: any;
  export const XAxis: any;
  export const YAxis: any;
  export const CartesianGrid: any;
  export const Tooltip: any;
  export const Cell: any;
}

declare module "axios" {
  export type AxiosResponse<T = any> = { data: T; status: number } & any;
  export type AxiosError = any;
  const axios: any;
  export default axios;
}

// Allow importing CSS and asset files without type errors
declare module "*.css" {
  const c: any;
  export default c;
}
declare module "*.svg" {
  const c: any;
  export default c;
}
declare module "*.png" {
  const c: any;
  export default c;
}
declare module "*.jpg" {
  const c: any;
  export default c;
}

// Node module stubs used by Vite
declare module "@vitejs/plugin-react" {
  const p: any;
  export default p;
}

// Global JSX namespace shim
declare global {
  namespace JSX {
    interface IntrinsicElements {
      [elem: string]: any;
    }
  }
}

// Provide a React namespace for type references like React.FC / React.FormEvent
declare namespace React {
  type FC<P = any> = (props: P & { children?: any }) => any;
  interface FormEvent<T = any> {
    readonly target: T;
    preventDefault(): void;
  }
}

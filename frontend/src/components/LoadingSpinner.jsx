/**
 * Ocean-themed loading spinner.
 */
export default function LoadingSpinner({ text = '' }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-12">
      <div className="relative w-12 h-12">
        {/* Outer ring */}
        <div className="absolute inset-0 rounded-full border-2 border-ocean-400/20" />
        {/* Spinning arc */}
        <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-ocean-400 animate-spin" />
        {/* Inner glow */}
        <div className="absolute inset-2 rounded-full bg-ocean-400/10 animate-pulse" />
      </div>
      {text && (
        <p className="text-sm text-slate-400 animate-pulse">{text}</p>
      )}
    </div>
  );
}

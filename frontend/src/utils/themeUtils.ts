// Theme utility functions for CardiacZ components
export const getThemeClasses = (theme: string = "light") => {
  const isDark = theme === "dark";

  return {
    // Main containers
    mainBg: isDark ? "bg-gray-800 text-gray-200" : "bg-white text-gray-800",
    secondaryBg: isDark ? "bg-gray-700/50" : "bg-gray-50",

    // Text colors
    titleText: isDark ? "text-gray-100" : "text-gray-800",
    primaryText: isDark ? "text-gray-200" : "text-gray-700",
    secondaryText: isDark ? "text-gray-400" : "text-gray-600",
    mutedText: isDark ? "text-gray-500" : "text-gray-500",

    // Button styles
    primaryButton: isDark
      ? "bg-blue-600 hover:bg-blue-700 text-white"
      : "bg-blue-500 hover:bg-blue-600 text-white",
    secondaryButton: isDark
      ? "bg-gray-600 hover:bg-gray-700 text-white"
      : "bg-gray-500 hover:bg-gray-600 text-white",

    // Status colors
    success: "text-green-400",
    error: isDark ? "text-red-400" : "text-red-600",
    warning: isDark ? "text-yellow-400" : "text-yellow-600",
    info: isDark ? "text-blue-400" : "text-blue-600",

    // Border styles
    border: isDark ? "border-gray-600" : "border-gray-200",
    focusBorder: isDark ? "border-blue-400" : "border-blue-500",

    // Alert/notification boxes
    successBox: isDark
      ? "bg-green-900/30 border-green-600 text-green-200"
      : "bg-green-50 border-green-200 text-green-700",
    errorBox: isDark
      ? "bg-red-900/30 border-red-600 text-red-200"
      : "bg-red-50 border-red-200 text-red-700",
    infoBox: isDark
      ? "bg-blue-900/30 border-blue-600 text-blue-200"
      : "bg-blue-50 border-blue-200 text-blue-700",
    warningBox: isDark
      ? "bg-yellow-900/30 border-yellow-600 text-yellow-200"
      : "bg-yellow-50 border-yellow-200 text-yellow-700",

    // Input styles
    input: isDark
      ? "bg-gray-700 border-gray-600 text-gray-200 placeholder-gray-400"
      : "bg-white border-gray-300 text-gray-900 placeholder-gray-500",

    // Card styles
    card: isDark ? "bg-gray-800 border-gray-700" : "bg-white border-gray-200",
    cardHover: isDark
      ? "hover:bg-gray-750 hover:border-gray-600"
      : "hover:bg-gray-50 hover:border-gray-300",

    // Icons
    iconPrimary: isDark ? "text-gray-400" : "text-gray-600",
    iconSecondary: isDark ? "text-gray-500" : "text-gray-500",

    // Scrollbar (if needed)
    scrollbar: isDark
      ? "scrollbar-thumb-gray-600 scrollbar-track-gray-800"
      : "scrollbar-thumb-gray-300 scrollbar-track-gray-100",
  };
};

// Helper function to combine theme classes
export const combineClasses = (
  ...classes: (string | undefined | boolean)[]
): string => {
  return classes.filter(Boolean).join(" ");
};

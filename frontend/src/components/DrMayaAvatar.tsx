import React from "react";

interface DrMayaAvatarProps {
  size?: "sm" | "md" | "lg" | "xl";
  className?: string;
}

const DrMayaAvatar: React.FC<DrMayaAvatarProps> = ({
  size = "md",
  className = "",
}) => {
  // Size mapping
  const sizeClasses = {
    sm: "w-8 h-8",
    md: "w-12 h-12",
    lg: "w-24 h-24",
    xl: "w-32 h-32",
  };

  // Use the local profile image
  const avatarUrl = "/mayaprofile.png";

  // Animation classes for "grand" effect
  const animationClass =
    size === "xl" || size === "lg" ? "animate-pulse-slow" : "";

  return (
    <div
      className={`relative rounded-full overflow-hidden border-2 border-pink-200 bg-pink-50 shadow-lg ${sizeClasses[size]} ${className} ${animationClass}`}
    >
      <div className="absolute inset-0 bg-gradient-to-tr from-pink-500/10 to-purple-500/10 z-10 pointer-events-none" />
      <img
        src={avatarUrl}
        alt="Dr. Maya"
        className="w-full h-full object-cover object-top transform hover:scale-110 transition-transform duration-500"
      />
    </div>
  );
};

export default DrMayaAvatar;

import { Link } from "@tanstack/react-router"
import { cn } from "@/lib/utils"

interface LogoProps {
  variant?: "full" | "icon" | "responsive"
  className?: string
  asLink?: boolean
}

export function Logo({
  variant = "full",
  className,
  asLink = true,
}: LogoProps) {
  // If it's a large logo (e.g. on AuthLayout where h-16 is passed), scale the text size
  const isLarge = className?.includes("h-16")
  
  // Clean classes by removing image height/size bounds to make text rendering clean
  const cleanClassName = className?.replace(/h-\d+|size-\d+/g, "") || ""

  const fullText = (
    <span className={cn(
      "font-extrabold tracking-tight text-foreground select-none",
      isLarge ? "text-3xl md:text-4xl" : "text-lg",
      cleanClassName
    )}>
      DevOps <span className="font-normal text-muted-foreground">Manager</span>
    </span>
  )

  const iconText = (
    <div className={cn(
      "flex items-center justify-center rounded-lg bg-primary text-primary-foreground font-extrabold shadow-sm select-none",
      isLarge ? "size-16 text-2xl" : "size-7 text-xs",
      cleanClassName
    )}>
      DM
    </div>
  )

  const content =
    variant === "responsive" ? (
      <>
        {/* Full logo displayed when sidebar is expanded */}
        <span className={cn(
          "font-extrabold text-lg tracking-tight text-foreground group-data-[collapsible=icon]:hidden select-none",
          cleanClassName
        )}>
          DevOps <span className="font-normal text-muted-foreground">Manager</span>
        </span>
        {/* Icon badge displayed only when sidebar is collapsed */}
        <div className={cn(
          "hidden size-7 items-center justify-center rounded-lg bg-primary text-primary-foreground font-extrabold text-xs shadow-sm group-data-[collapsible=icon]:flex select-none",
          cleanClassName
        )}>
          DM
        </div>
      </>
    ) : variant === "full" ? (
      fullText
    ) : (
      iconText
    )

  if (!asLink) {
    return content
  }

  return <Link to="/">{content}</Link>
}

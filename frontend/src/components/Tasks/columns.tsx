import type { ColumnDef } from "@tanstack/react-table"
import { Check, Copy } from "lucide-react"

import type { TaskPublic } from "@/client"
import { Button } from "@/components/ui/button"
import { useCopyToClipboard } from "@/hooks/useCopyToClipboard"
import { cn } from "@/lib/utils"
import { TaskActionsMenu } from "./TaskActionsMenu"

function CopyId({ id }: { id: string }) {
  const [copiedText, copy] = useCopyToClipboard()
  const isCopied = copiedText === id

  return (
    <div className="flex items-center gap-1.5 group">
      <span className="font-mono text-xs text-muted-foreground">{id}</span>
      <Button
        variant="ghost"
        size="icon"
        className="size-6 opacity-0 group-hover:opacity-100 transition-opacity"
        onClick={() => copy(id)}
      >
        {isCopied ? (
          <Check className="size-3 text-green-500" />
        ) : (
          <Copy className="size-3" />
        )}
        <span className="sr-only">Copy ID</span>
      </Button>
    </div>
  )
}

import { Badge } from "@/components/ui/badge"

export const columns: ColumnDef<TaskPublic>[] = [
  {
    accessorKey: "id",
    header: "ID",
    cell: ({ row }) => <CopyId id={row.original.id} />,
  },
  {
    accessorKey: "title",
    header: "Title",
    cell: ({ row }) => (
      <span className="font-medium">{row.original.title}</span>
    ),
  },
  {
    accessorKey: "description",
    header: "Description",
    cell: ({ row }) => {
      const description = row.original.description
      return (
        <span
          className={cn(
            "max-w-xs truncate block text-muted-foreground",
            !description && "italic",
          )}
        >
          {description || "No description"}
        </span>
      )
    },
  },
  {
    accessorKey: "status",
    header: "Status",
    cell: ({ row }) => {
      const status = row.original.status
      const variantMap: Record<string, "default" | "secondary" | "outline" | "destructive"> = {
        todo: "secondary",
        in_progress: "outline",
        done: "default",
        cancelled: "destructive",
      }
      const labelMap: Record<string, string> = {
        todo: "To Do",
        in_progress: "In Progress",
        done: "Done",
        cancelled: "Cancelled",
      }
      return (
        <Badge variant={variantMap[status] || "default"}>
          {labelMap[status] || status}
        </Badge>
      )
    },
  },
  {
    accessorKey: "priority",
    header: "Priority",
    cell: ({ row }) => {
      const priority = row.original.priority
      const colors: Record<string, string> = {
        low: "text-blue-500 bg-blue-500/10 hover:bg-blue-500/10",
        medium: "text-yellow-500 bg-yellow-500/10 hover:bg-yellow-500/10",
        high: "text-orange-500 bg-orange-500/10 hover:bg-orange-500/10",
        critical: "text-red-500 bg-red-500/10 hover:bg-red-500/10",
      }
      return (
        <Badge className={cn("capitalize border-0", colors[priority])}>
          {priority}
        </Badge>
      )
    },
  },
  {
    id: "actions",
    header: () => <span className="sr-only">Actions</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <TaskActionsMenu Task={row.original} />
      </div>
    ),
  },
]


import * as React from 'react'
import { cn } from '@/lib/utils'

const ChatMessageList = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, children, ...props }, ref) => (
  <div
    ref={ref}
    className={cn('flex flex-col gap-4 overflow-y-auto px-4 py-4', className)}
    {...props}
  >
    {children}
  </div>
))
ChatMessageList.displayName = 'ChatMessageList'

export { ChatMessageList }

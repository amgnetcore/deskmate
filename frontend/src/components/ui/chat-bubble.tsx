import * as React from 'react'
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/lib/utils'
import { Avatar, AvatarFallback } from './avatar'

const chatBubbleVariants = cva('flex gap-2 max-w-[85%]', {
  variants: {
    variant: {
      received: 'self-start flex-row',
      sent: 'self-end flex-row-reverse',
    },
  },
  defaultVariants: { variant: 'received' },
})

interface ChatBubbleProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof chatBubbleVariants> {}

const ChatBubble = React.forwardRef<HTMLDivElement, ChatBubbleProps>(
  ({ className, variant, children, ...props }, ref) => (
    <div ref={ref} className={cn(chatBubbleVariants({ variant }), className)} {...props}>
      {children}
    </div>
  ),
)
ChatBubble.displayName = 'ChatBubble'

interface ChatBubbleAvatarProps {
  src?: string
  fallback: string
  className?: string
}

const ChatBubbleAvatar: React.FC<ChatBubbleAvatarProps> = ({ fallback, className }) => (
  <Avatar className={cn('h-8 w-8 shrink-0', className)}>
    <AvatarFallback className="text-xs">{fallback}</AvatarFallback>
  </Avatar>
)

const chatBubbleMessageVariants = cva(
  'rounded-2xl px-4 py-2.5 text-sm leading-relaxed break-words',
  {
    variants: {
      variant: {
        received: 'bg-muted text-foreground rounded-tl-sm',
        sent: 'bg-primary text-primary-foreground rounded-tr-sm',
      },
      isLoading: {
        true: '',
        false: '',
      },
    },
    defaultVariants: { variant: 'received', isLoading: false },
  },
)

interface ChatBubbleMessageProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof chatBubbleMessageVariants> {
  isLoading?: boolean
}

const ChatBubbleMessage = React.forwardRef<HTMLDivElement, ChatBubbleMessageProps>(
  ({ className, variant, isLoading, children, ...props }, ref) => (
    <div
      ref={ref}
      className={cn(chatBubbleMessageVariants({ variant, isLoading }), className)}
      {...props}
    >
      {isLoading ? (
        <div className="flex items-center gap-1 py-1">
          <span className="h-2 w-2 animate-bounce rounded-full bg-current [animation-delay:-0.3s]" />
          <span className="h-2 w-2 animate-bounce rounded-full bg-current [animation-delay:-0.15s]" />
          <span className="h-2 w-2 animate-bounce rounded-full bg-current" />
        </div>
      ) : (
        children
      )}
    </div>
  ),
)
ChatBubbleMessage.displayName = 'ChatBubbleMessage'

export { ChatBubble, ChatBubbleAvatar, ChatBubbleMessage }

import { Request, Response, NextFunction } from 'express'

// Placeholder — implement JWT / session validation here
export function authenticate(_req: Request, _res: Response, next: NextFunction): void {
  next()
}

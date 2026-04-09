import { Request, Response, NextFunction } from 'express'

// Placeholder — implement role/permission checks here
export function authorize(_role: string) {
  return (_req: Request, _res: Response, next: NextFunction): void => {
    next()
  }
}

export const APP_ENV =
  import.meta.env.VITE_APP_ENV || import.meta.env.MODE || 'production'

export const IS_DEV = APP_ENV === 'dev'
export const IS_PROD = APP_ENV === 'production'

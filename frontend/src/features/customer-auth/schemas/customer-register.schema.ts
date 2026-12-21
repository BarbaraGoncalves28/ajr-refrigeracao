import { z } from 'zod'

export const customerRegisterSchema = z
  .object({
    name: z
      .string()
      .trim()
      .min(2, 'Informe seu nome completo.')
      .max(180, 'O nome deve ter no máximo 180 caracteres.'),

    phone: z
      .string()
      .trim()
      .min(8, 'Informe um telefone válido.')
      .max(30, 'Telefone inválido.'),

    whatsapp: z
      .string()
      .trim()
      .max(30, 'WhatsApp inválido.')
      .optional()
      .or(z.literal('')),

    email: z
      .email('Informe um e-mail válido.')
      .transform((value) => value.trim().toLowerCase()),

    password: z
      .string()
      .min(8, 'A senha deve ter pelo menos 8 caracteres.')
      .max(128, 'A senha deve ter no máximo 128 caracteres.'),

    confirmPassword: z.string().min(1, 'Confirme sua senha.'),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'As senhas não coincidem.',
    path: ['confirmPassword'],
  })

export type CustomerRegisterFormData = z.infer<
  typeof customerRegisterSchema
>
import {
  ArrowUpRight,
  Clock3,
  ShieldCheck,
  Snowflake,
  Wrench,
} from 'lucide-react'

import { BrandBenefit } from './components/brand-benefit'
import { BrandMark } from './components/brand-mark'

import './styles/brand-panel.css'

interface BrandPanelProps {
  audience?: 'admin' | 'customer'
}

export function BrandPanel({
  audience = 'admin',
}: BrandPanelProps) {
  const isCustomer = audience === 'customer'

  return (
    <section className="brand-panel">
      <div className="brand-panel__background" aria-hidden="true">
        <div className="brand-panel__orb brand-panel__orb--one" />
        <div className="brand-panel__orb brand-panel__orb--two" />
        <div className="brand-panel__grid" />
      </div>

      <div className="brand-panel__content">
        <header className="brand-panel__header">
          <BrandMark />

          <span className="brand-panel__system-label">
            {isCustomer ? 'ÁREA DO CLIENTE' : 'ÁREA ADMINISTRATIVA'}
          </span>
        </header>

        <div className="brand-panel__main">
          <div className="brand-panel__eyebrow">
            <span />
            {isCustomer ? 'ATENDIMENTO E CUIDADO' : 'GESTÃO E CONTROLE'}
          </div>

          <h1>
            {isCustomer ? (
              <>
                Cuidado e confiança
                <strong> em cada atendimento.</strong>
              </>
            ) : (
              <>
                Cuidando do seu negócio,
                <strong> em cada detalhe.</strong>
              </>
            )}
          </h1>

          <p className="brand-panel__description">
            {isCustomer
              ? 'Tenha seus dados e atendimentos organizados em um só lugar, com mais praticidade para acompanhar seus serviços.'
              : 'Uma plataforma centralizada para acompanhar serviços, clientes e operações da AJR Refrigeração com mais organização e eficiência.'}
          </p>

          <div className="brand-panel__benefits">
            {isCustomer ? (
              <>
                <BrandBenefit
                  icon={<Wrench size={19} />}
                  title="Solicitações de serviço"
                  description="Facilite o contato para solicitar atendimentos."
                />

                <BrandBenefit
                  icon={<Clock3 size={19} />}
                  title="Acompanhamento"
                  description="Tenha mais organização nas informações dos seus serviços."
                />

                <BrandBenefit
                  icon={<ShieldCheck size={19} />}
                  title="Conta protegida"
                  description="Seus dados ficam associados à sua conta."
                />
              </>
            ) : (
              <>
                <BrandBenefit
                  icon={<Wrench size={19} />}
                  title="Gestão de serviços"
                  description="Acompanhe solicitações e ordens de serviço."
                />

                <BrandBenefit
                  icon={<Clock3 size={19} />}
                  title="Controle operacional"
                  description="Organize atendimentos e agendamentos."
                />

                <BrandBenefit
                  icon={<ShieldCheck size={19} />}
                  title="Informações centralizadas"
                  description="Tenha os dados da operação em um só lugar."
                />
              </>
            )}
          </div>
        </div>

        <footer className="brand-panel__footer">
          <div className="brand-panel__footer-icon">
            <Snowflake size={16} />
          </div>

          <span>AJR Refrigeração · {isCustomer ? 'Área do cliente' : 'Gestão inteligente'}</span>

          <ArrowUpRight size={15} />
        </footer>
      </div>
    </section>
  )
}
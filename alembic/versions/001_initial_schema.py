"""001 Initial Database Schema

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-08-14
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # 1. Create customers table
    op.create_table(
        'customers',
        sa.Column('customer_id', sa.String(length=32), nullable=False),
        sa.Column('tenure_months', sa.Integer(), nullable=False),
        sa.Column('monthly_charges', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('total_spend', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('contract_type', sa.String(length=32), nullable=False),
        sa.Column('support_tickets_raised', sa.Integer(), nullable=False),
        sa.Column('discount_applied_pct', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column('usage_frequency', sa.Integer(), nullable=False),
        sa.Column('last_transaction_days_ago', sa.Integer(), nullable=False),
        sa.Column('price_change_pct', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column('churned', sa.Boolean(), nullable=False),
        sa.CheckConstraint('tenure_months >= 0', name='check_customer_tenure_non_negative'),
        sa.CheckConstraint('monthly_charges >= 0', name='check_customer_monthly_charges_non_negative'),
        sa.CheckConstraint('total_spend >= 0', name='check_customer_total_spend_non_negative'),
        sa.CheckConstraint("contract_type IN ('Month-to-month', '1-Year', '2-Year')", name='check_valid_contract_type'),
        sa.CheckConstraint('support_tickets_raised >= 0', name='check_support_tickets_non_negative'),
        sa.CheckConstraint('discount_applied_pct >= 0 AND discount_applied_pct <= 100', name='check_cust_discount_bounds'),
        sa.CheckConstraint('usage_frequency >= 0', name='check_usage_frequency_non_negative'),
        sa.CheckConstraint('last_transaction_days_ago >= 0', name='check_last_txn_days_non_negative'),
        sa.PrimaryKeyConstraint('customer_id')
    )
    op.create_index('idx_customers_churned', 'customers', ['churned'], unique=False)
    op.create_index('idx_customers_contract', 'customers', ['contract_type'], unique=False)
    op.create_index('idx_customers_recency', 'customers', ['last_transaction_days_ago'], unique=False)

    # 2. Create products table
    op.create_table(
        'products',
        sa.Column('product_id', sa.String(length=32), nullable=False),
        sa.Column('product_category', sa.String(length=64), nullable=False),
        sa.Column('base_price', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('true_elasticity', sa.Numeric(precision=6, scale=3), nullable=False, comment='Synthetic data ground truth. Exists for validation only; never expose to public API consumers.'),
        sa.Column('base_demand', sa.Integer(), nullable=False),
        sa.CheckConstraint('base_price > 0', name='check_base_price_positive'),
        sa.CheckConstraint('base_demand > 0', name='check_base_demand_positive'),
        sa.PrimaryKeyConstraint('product_id')
    )

    # 3. Create transactions table
    op.create_table(
        'transactions',
        sa.Column('transaction_id', sa.String(length=32), nullable=False),
        sa.Column('customer_id', sa.String(length=32), nullable=False),
        sa.Column('product_id', sa.String(length=32), nullable=False),
        sa.Column('transaction_date', sa.Date(), nullable=False),
        sa.Column('price', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('discount_applied_pct', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column('actual_price', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column('quantity_demanded', sa.Integer(), nullable=False),
        sa.CheckConstraint('price > 0', name='check_transaction_price_positive'),
        sa.CheckConstraint('discount_applied_pct >= 0 AND discount_applied_pct <= 100', name='check_txn_discount_bounds'),
        sa.CheckConstraint('actual_price > 0', name='check_actual_price_positive'),
        sa.CheckConstraint('quantity_demanded > 0', name='check_quantity_positive'),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.customer_id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['product_id'], ['products.product_id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('transaction_id')
    )
    op.create_index('idx_transactions_customer_id', 'transactions', ['customer_id'], unique=False)
    op.create_index('idx_transactions_date', 'transactions', ['transaction_date'], unique=False)
    op.create_index('idx_transactions_product_id', 'transactions', ['product_id'], unique=False)

def downgrade() -> None:
    op.drop_index('idx_transactions_product_id', table_name='transactions')
    op.drop_index('idx_transactions_date', table_name='transactions')
    op.drop_index('idx_transactions_customer_id', table_name='transactions')
    op.drop_table('transactions')

    op.drop_table('products')

    op.drop_index('idx_customers_recency', table_name='customers')
    op.drop_index('idx_customers_contract', table_name='customers')
    op.drop_index('idx_customers_churned', table_name='customers')
    op.drop_table('customers')

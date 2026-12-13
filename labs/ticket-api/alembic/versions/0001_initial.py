"""Initial integrated training schema, frozen at revision 0001."""
from alembic import op
import sqlalchemy as sa
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('accounts',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('subject',sa.String(100),nullable=False,unique=True),
        sa.Column('role',sa.String(20),nullable=False),
        sa.Column('is_active',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.CheckConstraint("role IN ('requester','agent','administrator')"))
    op.create_table('tickets',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('requester_id',sa.Integer(),sa.ForeignKey('accounts.id'),nullable=False),
        sa.Column('agent_id',sa.Integer(),sa.ForeignKey('accounts.id')),
        sa.Column('title',sa.String(200),nullable=False),
        sa.Column('description',sa.Text(),nullable=False),
        sa.Column('status',sa.String(20),nullable=False),
        sa.CheckConstraint("status IN ('open','in_progress','resolved')"))
    op.create_table('comments',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('ticket_id',sa.Integer(),sa.ForeignKey('tickets.id'),nullable=False),
        sa.Column('author_id',sa.Integer(),sa.ForeignKey('accounts.id'),nullable=False),
        sa.Column('body',sa.Text(),nullable=False))
    op.create_table('idempotency_records',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('requester_id',sa.Integer(),sa.ForeignKey('accounts.id'),nullable=False),
        sa.Column('key',sa.String(128),nullable=False),
        sa.Column('request_hash',sa.String(64),nullable=False),
        sa.Column('ticket_id',sa.Integer(),sa.ForeignKey('tickets.id')),
        sa.UniqueConstraint('requester_id','key',name='uq_requester_key'))
    op.create_table('outbox_events',
        sa.Column('id',sa.String(36),primary_key=True),
        sa.Column('ticket_id',sa.Integer(),sa.ForeignKey('tickets.id'),nullable=False),
        sa.Column('requester_id',sa.Integer(),sa.ForeignKey('accounts.id'),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),
        sa.Column('delivered_at',sa.DateTime(timezone=True)))
    op.create_table('inbox_notifications',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('event_id',sa.String(36),sa.ForeignKey('outbox_events.id'),nullable=False,unique=True),
        sa.Column('ticket_id',sa.Integer(),sa.ForeignKey('tickets.id'),nullable=False),
        sa.Column('requester_id',sa.Integer(),sa.ForeignKey('accounts.id'),nullable=False),
        sa.Column('body',sa.String(200),nullable=False))


def downgrade():
    for table in ['inbox_notifications','outbox_events','idempotency_records','comments','tickets','accounts']:
        op.drop_table(table)

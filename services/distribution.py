import random
from sqlalchemy.orm import Session
from database import Operator, OperatorSource, Contact


class DistributionService:
    @staticmethod
    def find_available_operator(db: Session, source_id: int) -> Operator:
        available_operators = (
            db.query(Operator)
            .join(OperatorSource, Operator.id == OperatorSource.operator_id)
            .filter(
                Operator.is_active == True,
                OperatorSource.source_id == source_id,
                Operator.current_load < Operator.load_limit
            )
            .all()
        )

        if not available_operators:
            return None

        operators_with_weights = []
        weights = []

        for operator in available_operators:
            operator_source = (
                db.query(OperatorSource)
                .filter(
                    OperatorSource.operator_id == operator.id,
                    OperatorSource.source_id == source_id
                )
                .first()
            )

            if operator_source:
                operators_with_weights.append(operator)
                weights.append(operator_source.traffic_weight)

        if not operators_with_weights:
            return None

        selected_operator = random.choices(operators_with_weights, weights=weights, k=1)[0]
        return selected_operator

    @staticmethod
    def update_operator_load(db: Session, operator_id: int, change: int):
        operator = db.query(Operator).filter(Operator.id == operator_id).first()
        if operator:
            new_load = operator.current_load + change
            if new_load >= 0:
                operator.current_load = new_load
                db.commit()

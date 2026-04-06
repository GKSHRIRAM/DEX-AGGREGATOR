from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_session
from app.engine.route_calculator import route_calculator
from app.models import SearchHistory, Transaction, Transaction_Path, Best_Rate, TokenPair, User
from app.middleware.auth_middleware import get_current_user
import json
from sqlalchemy.future import select

router = APIRouter()

class SwapQuoteRequest(BaseModel):
    from_token: str
    to_token: str
    amount: float

@router.post("/quote")
async def get_swap_quote(
    request: SwapQuoteRequest,
    db: AsyncSession = Depends(get_async_session),
    active_user: User = Depends(get_current_user)
):
    try:
        if request.amount <= 0:
            raise HTTPException(status_code=400, detail="Amount must be positive")
            
        result = await route_calculator.get_best_routes(
            db, request.from_token, request.to_token, request.amount
        )
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
            
        # Normally save to search history here:
        pair_res = await db.execute(
            select(TokenPair).where(
                (TokenPair.base_token == request.from_token) & 
                (TokenPair.quote_token == request.to_token)
            )
        )
        pair = pair_res.scalar_one_or_none()
        pair_id = pair.id if pair else 1
        
        best_route = result["routes"][0]
        
        # 1. Transaction Table
        txn = Transaction(
            user_id=active_user.id, # Actual JWT injected user!
            pair_id=pair_id,
            amount=request.amount,
            result_amount=best_route["output_amount"],
            conversion_type="Multi-Hop" if len(best_route["hops"]) > 1 else "Direct",
            best_route_json=json.dumps(result),
            status="computed"
        )
        db.add(txn)
        await db.flush() # Get transaction ID
        
        # 2. Transaction_Path Table (Insert each generated routing hop)
        paths = []
        for i, hop in enumerate(best_route["hops"]):
            paths.append(Transaction_Path(
                transaction_id=txn.id,
                pair_id=pair_id, # Simplified reference mapping
                step_order=i+1,
                step_rate=hop["effective_rate"]
            ))
        db.add_all(paths)
        
        # 3. Best_Rate Table
        db.add(Best_Rate(
            transaction_id=txn.id,
            final_rate=best_route["output_amount"] / request.amount,
            conversion_type=txn.conversion_type
        ))
        
        await db.commit()
            
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

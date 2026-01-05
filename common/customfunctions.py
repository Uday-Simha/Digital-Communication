from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.transaction_models import STPCountries, STPPayRollHeader, STPStates


async def validate_active_state_null(state_name: str, session: AsyncSession):
    if state_name is None:
        return

    # Use ILIKE for case-insensitive comparison
    stmt = select(STPStates).filter(STPStates.StateName.ilike(state_name), STPStates.IsActive == True)
    result = await session.execute(stmt)
    active_state = result.scalars().first()

    if not active_state:
        raise HTTPException(status_code=400, detail=f"State {state_name} is inactive or does not exist.")
   
    return active_state.StateId

async def validate_active_country(country:str,session: AsyncSession):
    stmt = select(STPCountries).filter(STPCountries.CountryName.ilike(country),STPCountries.IsActive == True)
    result = await session.execute(stmt)
    active_country = result.scalars().first()

    if not active_country:
        raise HTTPException(status_code=400,detail=f"Country {country} is inactive or does not exist.")
    return active_country.CountryCode
  

 
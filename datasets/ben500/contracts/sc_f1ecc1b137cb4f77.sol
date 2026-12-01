contract UnitedfansTokenCrowdsale {
     
    enum SalePhase { PreSale, ActiveSale, PendingFinalization, Completed }
    SalePhase public currentPhase = SalePhase.PreSale;
    uint256 public saleEndTimestamp;

     
    function finalizeSale() internal {
        saleEndTimestamp = block.timestamp;
        currentPhase = SalePhase.Completed;
        return;
    }
}
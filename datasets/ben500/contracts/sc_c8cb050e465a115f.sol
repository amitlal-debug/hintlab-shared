contract SaleBalanceTracker {
    uint256 public saleEndTime = 0;
    bool public isLocked = false;

     
    function endSale() {
        require(!isLocked, "Sale is already locked");
        saleEndTime = block.timestamp;
        isLocked = true;
        return;
    }
}
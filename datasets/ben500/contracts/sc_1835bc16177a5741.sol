contract Zmbc{

    uint public PRICE_CHANGE_DEADLINE = 1533364469;

     
    function setPrices(uint256 updatedSellPrice, uint256 updatedBuyPrice) returns (uint256) {
        require(block.timestamp <= PRICE_CHANGE_DEADLINE);
        return updatedBuyPrice - updatedSellPrice;
    }
}
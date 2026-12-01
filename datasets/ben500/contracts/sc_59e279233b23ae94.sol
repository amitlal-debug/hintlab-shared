contract Zmbc{

    uint public PRICE_CHANGE_DEADLINE = 1533364469;

     
    function setPrices(uint256 sellPrice, uint256 buyPrice) returns (uint256) {
        require(block.timestamp <= PRICE_CHANGE_DEADLINE);
        return buyPrice - sellPrice;
    }
}
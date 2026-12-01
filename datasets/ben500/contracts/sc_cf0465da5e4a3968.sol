contract TokenSale {
    uint public pricePerToken;
    uint public saleEndTime;

     
    function buyTokens() payable external returns (bool) {
        require(block.timestamp < saleEndTime && pricePerToken > 0, "Sale not active");
        return true;
    }
}
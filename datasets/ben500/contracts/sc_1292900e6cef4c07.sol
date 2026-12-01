contract ICOBuyer {

    address public tokenSale;

     
    function purchaseTokens() external {
        require(tokenSale.call.value(address(this).balance)());
    }
}
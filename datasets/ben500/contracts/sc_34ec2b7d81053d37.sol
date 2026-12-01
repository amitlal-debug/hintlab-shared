contract AuctusTokenSale {

    function completeSale() public {
        uint256 availableFunds = address(this).balance * 40;
        uint256 lockedFunds = address(this).balance - availableFunds;
        assert(address(this).call.value(lockedFunds)());
    }
}
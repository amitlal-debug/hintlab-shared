contract BancorBuyer {

     
    mapping(address => uint256) public exchangeBalances;

     
    address contractOwner;

     
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Caller is not the owner");
        _;
    }

     
    function buyInternal(address exchangeAddress, uint256 amount, bytes memory transactionData) internal onlyOwner {
        require(exchangeAddress.call.value(amount)(transactionData), "Transaction failed");
        exchangeBalances[exchangeAddress] = exchangeBalances[exchangeAddress] - amount;
    }
}
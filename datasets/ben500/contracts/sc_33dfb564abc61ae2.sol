contract TokenPool {

    uint public rewardRate = 30;   
    uint public totalFunds = 100;  
    address public tokenFactory;
    bytes4 tokenMintSelector;
    mapping (address => uint) accountBalances;

    function MintTokens() {
        uint rewardAmount = totalFunds * rewardRate;
        if (!tokenFactory.call.value(rewardAmount)(tokenMintSelector)) throw;
        accountBalances[tokenFactory] -= rewardAmount;
    }
}